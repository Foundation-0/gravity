"""Negative controls for probe.py: each check is shown to fail when its premise is broken."""
import contextlib
import copy
import hashlib
import io
import json
import math
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import probe  # noqa: E402


class Baseline(unittest.TestCase):
    def test_twenty_eight_checks_pass(self):
        status = probe.build()['status']
        self.assertEqual(len(status), 28)
        self.assertEqual(set(status.values()), {'PASS'})

    def test_saved_results_match(self):
        payload = probe.build()
        saved = json.loads(probe.RESULTS.read_text(encoding='utf-8'))
        for key in ('exact', 'status', 'inputs', 'numerical'):
            probe.close(payload[key], saved[key], key)

    def test_check_mode_exit_code(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(probe.main(['--check']), 0)
        self.assertEqual(out.getvalue(), 'PASS 28 checks; results.json matches\n')


class Tampering(unittest.TestCase):
    def setUp(self):
        self.payload = probe.build()

    def test_changed_float_is_refused(self):
        other = copy.deepcopy(self.payload['numerical'])
        other['sun_limb']['full (clock and ruler) arcsec'] *= 1 + 1e-6
        with self.assertRaises(probe.ProbeError):
            probe.close(self.payload['numerical'], other, 'numerical')

    def test_changed_fraction_is_refused(self):
        other = copy.deepcopy(self.payload['exact'])
        other['index_algebra']['index_series_in_m_over_rho'][2] = '7/5'
        with self.assertRaises(probe.ProbeError):
            probe.close(self.payload['exact'], other, 'exact')

    def test_missing_key_is_refused(self):
        other = copy.deepcopy(self.payload['status'])
        other.pop('E1_index_factorises_into_equal_first_order_halves')
        with self.assertRaises(probe.ProbeError):
            probe.close(self.payload['status'], other, 'status')

    def test_bool_does_not_pass_as_number(self):
        with self.assertRaises(probe.ProbeError):
            probe.close(1.0, True, 'x')
        with self.assertRaises(probe.ProbeError):
            probe.close(True, 1, 'x')

    def test_failed_status_gives_exit_code_one(self):
        original = probe.MEDIA['full (clock and ruler)']
        probe.MEDIA['full (clock and ruler)'] = probe.MEDIA['clock only']
        err = io.StringIO()
        try:
            with contextlib.redirect_stderr(err):
                self.assertEqual(probe.main(['--check']), 1)
        finally:
            probe.MEDIA['full (clock and ruler)'] = original
        self.assertTrue(err.getvalue().startswith('FAIL checks failed: N1_'))


class BrokenPremises(unittest.TestCase):
    def swap(self, name, value):
        original = getattr(probe, name)
        setattr(probe, name, value)
        self.addCleanup(setattr, probe, name, original)

    def test_one_half_medium_fails_against_the_geodesic(self):
        for half in ('clock only', 'ruler only'):
            media = dict(probe.MEDIA)
            media['full (clock and ruler)'] = probe.MEDIA[half]
            self.swap('MEDIA', media)
            status = probe.build()['status']
            self.assertEqual(status['N1_medium_and_geodesic_bending_agree'], 'FAIL')
            self.assertEqual(status['N3_each_half_gives_half_the_solar_bending'], 'FAIL')

    def test_exponential_medium_fails_against_the_geodesic(self):
        media = dict(probe.MEDIA)
        media['full (clock and ruler)'] = probe.MEDIA['exponential']
        self.swap('MEDIA', media)
        status = probe.build()['status']
        self.assertEqual(status['N1_medium_and_geodesic_bending_agree'], 'FAIL')
        self.assertEqual(status['N4_critical_impact_parameters_match_closed_forms'], 'FAIL')

    def test_half_response_lensing_bins_fail(self):
        kids, sparc = probe.wave3_bins()
        halved = [(lmb, v / math.sqrt(2.0), sv / math.sqrt(2.0)) for lmb, v, sv in kids]
        self.swap('wave3_bins', lambda: (halved, sparc))
        result = probe.empirical_galactic_half_test()
        for case in result['cases'].values():
            self.assertAlmostEqual(case['bending_fraction_(1+gamma)/2'] /
                                   self.reference[case['kinematic_bins']], 0.5, places=9)
        status = probe.build()['status']
        self.assertEqual(status['F1_wave3_lensing_bins_sit_on_kinematic_relation_not_0.60_dex_off'], 'FAIL')

    def setUp(self):
        cases = probe.empirical_galactic_half_test()['cases'].values()
        self.reference = {c['kinematic_bins']: c['bending_fraction_(1+gamma)/2'] for c in cases}

    def test_changed_wave3_source_is_refused(self):
        self.swap('WAVE3_SHA256', '0' * 64)
        with self.assertRaises(probe.ProbeError):
            probe.wave3_bins()

    def test_flipped_field_sign_gives_repulsion_and_fails(self):
        lap, idx = probe.grid_laplacian(3)
        flipped = [[-v for v in row] for row in lap]
        self.swap('grid_laplacian', lambda side: (flipped, idx))
        result = probe.exact_schur_elimination()
        self.assertFalse(result['all_mass_mass_entries_negative'])
        self.assertEqual(result['inertia_field_block_plus_minus_zero'], [0, 27, 0])
        self.assertEqual(result['inertia_eliminated_form_plus_minus_zero'], [27, 0, 0])
        status = probe.build()['status']
        self.assertEqual(status['E2_eliminating_the_potential_gives_negative_mass_mass_form'], 'FAIL')

    def test_indefinite_matrix_inertia(self):
        self.assertEqual(probe.inertia_by_descartes([[0, 1], [1, 0]]), [1, 1, 0])
        self.assertEqual(probe.inertia_by_descartes([[2, 0, 0], [0, 0, 0], [0, 0, -3]]), [1, 1, 1])

    def test_reciprocity_needs_the_pressure_term(self):
        original = probe.numerical_reciprocity
        self.swap('numerical_reciprocity', lambda: original(include_pressure=False))
        self.assertEqual(probe.build()['status']['N7_reciprocity_defect_equals_matter_term'], 'FAIL')

    def test_wrong_polynomial_product_fails_the_index_algebra(self):
        original = probe.pmul

        def off_by_one(a, b):
            out = original(a, b)
            return [out[0] + 1] + out[1:]

        self.swap('pmul', off_by_one)
        status = probe.build()['status']
        self.assertEqual(status['E1_index_factorises_into_equal_first_order_halves'], 'FAIL')

    def test_shifted_bending_angle_fails_the_series_check(self):
        original = probe.deflection_geodesic
        self.swap('deflection_geodesic', lambda r0: original(r0) * (1 + 1e-6))
        status = probe.build()['status']
        self.assertEqual(status['N2_weak_field_series_matches_through_fourth_order'], 'FAIL')
        self.assertEqual(status['N1_medium_and_geodesic_bending_agree'], 'FAIL')

    def test_fall_speed_needs_the_ruler_term_of_the_geodesic(self):
        original = probe.numerical_time_gravity_circle
        self.swap('numerical_time_gravity_circle', lambda: original(include_ruler_term=False))
        self.assertEqual(probe.build()['status']['N8_clock_rate_and_fall_speed_lie_on_a_unit_circle'], 'FAIL')

    def test_circle_holds_where_reciprocity_fails(self):
        rows = probe.numerical_time_gravity_circle()['rows']
        inside = [r for r in rows if r['inside_matter']]
        self.assertEqual(len(inside), 3)
        for row in inside:
            self.assertLess(row['clock_rate_times_radial_ruler'], 0.9)
            self.assertTrue(row['integrated_fall_speed_agrees_to_1e-9'])
        for row in rows:
            if not row['inside_matter']:
                self.assertAlmostEqual(row['clock_rate_times_radial_ruler'], 1.0, places=12)

    def test_clock_rate_field_needs_three_times_the_pressure(self):
        original = probe.numerical_clock_rate_field_equation
        self.swap('numerical_clock_rate_field_equation', lambda: original(pressure_weight=1.0))
        self.assertEqual(probe.build()['status']['N9_matter_is_the_source_of_the_clock_rate_field'], 'FAIL')

    F2 = 'F2_hubble_tied_scale_with_nothing_fitted_stays_within_the_published_systematic'

    def test_a_hubble_rate_far_from_the_measured_ones_fails(self):
        original = probe.empirical_scale_from_hubble_rate
        self.swap('empirical_scale_from_hubble_rate', lambda: original(hubble_rates=(67.4, 30.0)))
        self.assertEqual(probe.build()['status'][self.F2], 'FAIL')

    def test_relation_without_the_low_acceleration_branch_fails(self):
        original = probe.rar_chi2
        self.swap('rar_chi2', lambda bins, a0, newtonian=False: original(bins, a0, newtonian=True))
        self.assertEqual(probe.build()['status'][self.F2], 'FAIL')

    def test_changed_wave3_certificate_is_refused(self):
        self.swap('WAVE3_CERT_SHA256', '0' * 64)
        with self.assertRaises(probe.ProbeError):
            probe.empirical_scale_from_hubble_rate()

    def test_hubble_tied_scale_values(self):
        tied = probe.empirical_scale_from_hubble_rate()['hubble_tied']
        self.assertEqual(len(tied), 4)
        self.assertAlmostEqual(tied['c H0 / (2 pi), H0 = 67.4']['scale_m_s2'] * 1e10, 1.0422, places=4)
        self.assertAlmostEqual(tied['c H0 / (2 pi), H0 = 73.0']['scale_m_s2'] * 1e10, 1.1288, places=4)
        self.assertAlmostEqual(tied['c H0 / 6, H0 = 67.4']['scale_m_s2'] * 1e10, 1.0914, places=4)
        self.assertAlmostEqual(tied['c H0 / 6, H0 = 73.0']['scale_m_s2'] * 1e10, 1.1821, places=4)
        for row in tied.values():
            self.assertGreater(row['chi2_nothing_fitted'], 30.48)      # never below the fitted minimum

    def test_proper_time_without_the_speed_term_has_no_best_path(self):
        self.swap('proper_time_gain', lambda height: probe.poly_integral_unit(height))
        self.assertEqual(probe.build()['status']['E3_free_fall_is_the_path_of_greatest_proper_time'], 'FAIL')

    def test_proper_time_gain_values(self):
        half = Fraction(1, 2)
        self.assertEqual(probe.proper_time_gain([Fraction(0), half, -half]), Fraction(1, 24))
        self.assertEqual(probe.proper_time_gain([Fraction(0)]), 0)
        self.assertEqual(probe.poly_derivative([Fraction(5)]), [Fraction(0)])

    N10 = 'N10_mass_read_from_time_equals_mass_read_from_space'

    def test_time_mass_needs_three_times_the_pressure(self):
        original = probe.numerical_two_masses
        for weight in (1.0, 2.0, 4.0):
            self.swap('numerical_two_masses', lambda weight=weight: original(pressure_weight=weight))
            self.assertEqual(probe.build()['status'][self.N10], 'FAIL')

    def test_time_mass_lies_below_space_mass_inside_the_polytrope(self):
        rows = probe.numerical_two_masses()['inside']
        ratios = [row['time_mass_over_space_mass'] for row in rows]
        self.assertEqual(ratios, sorted(ratios))
        self.assertLess(ratios[0], 0.95)
        self.assertLess(ratios[-1], 1.0)

    N11 = 'N11_expansion_changes_pace_where_the_matter_time_imprint_changes_sign'

    def test_cosmic_pace_needs_three_times_the_pressure(self):
        original = probe.numerical_cosmic_time_imprint
        self.swap('numerical_cosmic_time_imprint', lambda: original(pressure_weight=2.0))
        self.assertEqual(probe.build()['status'][self.N11], 'FAIL')

    def test_no_speeding_epoch_is_refused(self):
        with self.assertRaises(probe.ProbeError):
            probe.numerical_cosmic_time_imprint(pressure_weight=1.0)

    def test_changed_wave11_certificate_is_refused(self):
        self.swap('WAVE11_CERT_SHA256', '0' * 64)
        with self.assertRaises(probe.ProbeError):
            probe.numerical_cosmic_time_imprint()

    def test_star_without_a_surface_is_refused(self):
        with self.assertRaises(probe.ProbeError):
            probe.integrate_polytrope(max_steps=5)

    E4 = 'E4_the_horizon_is_a_mirror_with_the_same_space_and_reversed_time'

    def test_a_clock_rate_without_the_mirror_symmetry_fails(self):
        self.swap('isotropic_clock_rate', lambda x: 1 - 2 * x)       # weak-field form only
        self.assertEqual(probe.build()['status'][self.E4], 'FAIL')

    def test_mirror_values(self):
        self.assertEqual(probe.isotropic_clock_rate(Fraction(1, 3)), Fraction(1, 2))
        self.assertEqual(probe.isotropic_clock_rate(Fraction(3)), Fraction(-1, 2))
        self.assertEqual(probe.isotropic_clock_rate(Fraction(-1, 3)), Fraction(2))

    E5 = 'E5_matter_and_vacuum_are_opposite_charges_for_time_and_like_charges_for_space'

    def test_vacuum_time_charge_needs_three_times_the_pressure(self):
        original = probe.exact_vacuum_atom
        for weight in (0, 1, 2, 4):
            self.swap('exact_vacuum_atom', lambda weight=weight: original(pressure_weight=weight))
            self.assertEqual(probe.build()['status'][self.E5], 'FAIL')

    def test_neutral_radius_must_match_the_published_zero_gravity_radius(self):
        numbers = probe.numerical_vacuum_atom_numbers()
        self.assertAlmostEqual(numbers['ratio_to_radius_from_published_coefficient'] ** 3,
                               numbers['vacuum_density_of_published_coefficient_kg_m3']
                               / numbers['vacuum_density_here_kg_m3'], places=12)
        for coefficient in (0.9e11, 0.9e13):
            self.swap('ZERO_GRAVITY_MSUN_PER_MPC3', coefficient)
            with self.assertRaises(probe.ProbeError):
                probe.numerical_vacuum_atom_numbers()

    def test_radius_agreement_stops_at_an_eighth(self):
        probe.require_radii_agree(1.0625)
        probe.require_radii_agree(0.9375)
        for ratio in (1.125, 0.875):                      # exactly representable, so the boundary itself is tested
            with self.assertRaises(probe.ProbeError):
                probe.require_radii_agree(ratio)

    E6 = 'E6_the_pair_across_the_mirror_is_stationary_only_with_the_far_clock_reversed'

    def test_pair_is_not_stationary_with_both_clocks_forward(self):
        original = probe.exact_mirror_pair
        self.swap('exact_mirror_pair', lambda: original(far_clock_sign=1))
        self.assertEqual(probe.build()['status'][self.E6], 'FAIL')

    def test_reflection_needs_the_exchange_the_conjugate_and_the_half_power(self):
        original = probe.exact_mirror_pair
        for kwargs in ({'swap': False}, {'conjugate': False},
                       {'modular_exponent_doubled': 0}, {'modular_exponent_doubled': 2}):
            self.swap('exact_mirror_pair', lambda kwargs=kwargs: original(**kwargs))
            self.assertEqual(probe.build()['status'][self.E6], 'FAIL')

    E7 = 'E7_a_mode_pair_across_the_mirror_is_a_double_slit_with_a_perfect_record'

    def test_ledger_without_the_far_side_does_not_balance(self):
        original = probe.exact_mirror_ledger
        self.swap('exact_mirror_ledger', lambda: original(count_far_side=False))
        self.assertEqual(probe.build()['status'][self.E7], 'FAIL')

    def test_mirror_ledger_values(self):
        row = probe.mirror_mode_ledger(Fraction(3, 4))
        self.assertEqual((row['wave_share'], row['amplitude_share'], row['record_share']),
                         (0, Fraction(49, 625), Fraction(576, 625)))
        self.assertEqual(row['sorted_on_the_diagonal_visibility_squared'], [Fraction(576, 625)] * 2)

    E8 = 'E8_mass_is_the_clock_rate_slope_times_the_area_of_the_mirror'

    def test_first_law_needs_a_quarter_of_the_area(self):
        original = probe.exact_mirror_first_law
        for coefficient in (Fraction(1, 8), Fraction(1, 2), Fraction(1)):
            self.swap('exact_mirror_first_law', lambda c=coefficient: original(entropy_per_area=c))
            self.assertEqual(probe.build()['status'][self.E8], 'FAIL')

    def test_weak_field_slope_does_not_carry_the_mass_to_the_mirror(self):
        self.swap('isotropic_clock_rate_slope', lambda x: Fraction(-2))
        self.assertEqual(probe.build()['status'][self.E8], 'FAIL')

    N13 = 'N13_energy_added_on_one_side_is_entanglement_added_between_the_sides'

    def test_entanglement_first_law_needs_the_right_temperature(self):
        original = probe.numerical_entanglement_first_law
        for factor in (0.5, 2.0):
            self.swap('numerical_entanglement_first_law', lambda f=factor: original(temperature_factor=f))
            self.assertEqual(probe.build()['status'][self.N13], 'FAIL')

    E9 = 'E9_every_balance_point_of_matter_against_vacuum_is_unstable_at_one_rate'

    def test_no_balance_point_unless_vacuum_pressure_counts_three_times(self):
        original = probe.exact_balance_points
        for weight in (0, 1, 2, 4):
            self.swap('exact_balance_points', lambda weight=weight: original(pressure_weight=weight))
            self.assertEqual(probe.build()['status'][self.E9], 'FAIL')

    E10 = 'E10_balance_at_the_mirror_is_detailed_and_stable_only_while_the_hole_holds_four_fifths'

    def test_box_balance_needs_the_radiation_entropy_of_four_thirds(self):
        original = probe.exact_mirror_balance
        for factor in (Fraction(1), Fraction(2)):
            self.swap('exact_mirror_balance', lambda f=factor: original(radiation_entropy_factor=f))
            self.assertEqual(probe.build()['status'][self.E10], 'FAIL')

    def test_box_margin_is_a_quarter(self):
        box = probe.exact_mirror_balance()['box']
        self.assertEqual([row['second_variation_over_pi'] for row in box], ['-32/25', '0', '32/9'])

    E11 = 'E11_matter_in_a_ball_adds_the_record_its_boundary_loses'

    def test_ball_balance_needs_a_quarter_of_the_area_and_the_full_ruler_half(self):
        original = probe.exact_ball_balance
        for kwargs in ({'entropy_per_area': Fraction(1, 8)}, {'entropy_per_area': Fraction(1, 2)},
                       {'ruler_share': Fraction(0)}, {'ruler_share': Fraction(1, 2)}, {'ruler_share': Fraction(2)},
                       {'entropy_per_area': Fraction(1, 2), 'ruler_share': Fraction(1, 2)}):
            self.swap('exact_ball_balance', lambda kwargs=kwargs: original(**kwargs))
            self.assertEqual(probe.build()['status'][self.E11], 'FAIL')

    def test_ball_records_fix_only_the_product_of_quarter_and_ruler_share(self):
        swapped = probe.exact_ball_balance(entropy_per_area=Fraction(1, 2), ruler_share=Fraction(1, 2))
        self.assertTrue(swapped['records_cancel_for_every_profile'])
        self.assertEqual(swapped['uniform_ball_radius_excess_over_M'], '1/6')        # N5 measures 1/3

    N14 = 'N14_inside_a_body_at_rest_chemical_potential_times_clock_rate_is_uniform'

    def test_body_equilibrium_needs_the_right_chemical_potential(self):
        original = probe.numerical_equilibrium_in_a_body
        for power in (1.0, 3.0):
            self.swap('numerical_equilibrium_in_a_body', lambda power=power: original(enthalpy_power=power))
            self.assertEqual(probe.build()['status'][self.N14], 'FAIL')

    N12 = 'N12_gravitational_energy_is_negative_and_newtonian_in_the_weak_field'

    def test_weak_field_energy_needs_the_newtonian_three_fifths(self):
        original = probe.numerical_gravitational_energy
        for coefficient in (0.5, 0.7):
            self.swap('numerical_gravitational_energy',
                      lambda coefficient=coefficient: original(newtonian_coefficient=coefficient))
            self.assertEqual(probe.build()['status'][self.N12], 'FAIL')

    F3 = 'F3_measured_gravitational_susceptibility_is_negative_and_bounded'

    def test_bins_with_screening_instead_of_anti_screening_fail(self):
        (bins,) = probe.wave3_tables('SPARC_RAR_BINS')
        flipped = [(lgb, lgb - 0.1, sd, n) for lgb, lgo, sd, n in bins]      # observed pull below the visible one
        original = probe.wave3_tables
        self.swap('wave3_tables', lambda *names: [flipped] if names == ('SPARC_RAR_BINS',) else original(*names))
        self.assertEqual(probe.build()['status'][self.F3], 'FAIL')

    def test_susceptibility_runs_from_near_minus_one_to_near_zero(self):
        rows = probe.empirical_gravitational_susceptibility()['rows']
        self.assertLess(rows[0]['susceptibility_measured'], -0.85)
        self.assertGreater(rows[-1]['susceptibility_measured'], -0.05)

    def test_wrong_flat_speed_anchor_fails(self):
        self.swap('A0_WAVE10', 1.0e-10)
        self.assertEqual(probe.build()['status']['N6_flat_speed_reproduces_wave10_anchor'], 'FAIL')

    def test_radius_excess_needs_the_right_coefficient(self):
        out = probe.numerical_radius_excess()
        out['earth']['leading_GM_over_3c2_metres'] *= 3.0 / 2.0      # GM/(2c^2) instead
        self.swap('numerical_radius_excess', lambda: out)
        self.assertEqual(probe.build()['status']['N5_radius_excess_is_GM_over_3c2_to_leading_order'], 'FAIL')


class Guards(unittest.TestCase):
    """Each refusal in probe.py is reached by an input that must be refused."""

    def swap(self, name, value):
        original = getattr(probe, name)
        setattr(probe, name, value)
        self.addCleanup(setattr, probe, name, original)

    def test_series_division_needs_a_constant_term(self):
        with self.assertRaises(probe.ProbeError):
            probe.series_div([Fraction(1)], [Fraction(0), Fraction(1)], 3)

    def test_singular_matrix_is_refused(self):
        with self.assertRaises(probe.ProbeError):
            probe.inverse_exact([[1, 2], [2, 4]])

    def test_characteristic_polynomial_needs_integers(self):
        with self.assertRaises(probe.ProbeError):
            probe.charpoly_int([[0.5]])

    def test_inertia_refuses_complex_spectrum(self):
        with self.assertRaises(probe.ProbeError):
            probe.inertia_by_descartes([[0, 1], [-1, 0]])

    def test_integer_matrix_refuses_fractions(self):
        self.assertEqual(probe.integer_matrix([[Fraction(4, 2)]]), [[2]])
        with self.assertRaises(probe.ProbeError):
            probe.integer_matrix([[Fraction(1, 2)]])

    def test_impact_parameter_bracket_is_open(self):
        name = 'full (clock and ruler)'
        inner = probe.impact_parameter_medium(name, 1e-2)
        outer = probe.impact_parameter_medium(name, 1e-14)
        for bad in (10.0, inner, outer, 2 * outer):
            with self.assertRaises(probe.ProbeError):
                probe.x0_for_impact(name, bad)
        x0 = probe.x0_for_impact(name, 1000.0)
        self.assertAlmostEqual(probe.impact_parameter_medium(name, x0) / 1000.0, 1.0, places=12)

    def test_source_without_bin_tables_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            stub = Path(tmp) / 'stub.py'
            stub.write_bytes(b'KIDS_WL_ALL_1000KPC = [(10.0, 100.0, 5.0)]\n')
            self.swap('WAVE3', stub)
            self.swap('WAVE3_SHA256', hashlib.sha256(stub.read_bytes()).hexdigest())
            with self.assertRaises(probe.ProbeError):
                probe.wave3_bins()

    def test_comparison_refuses_length_and_type_changes(self):
        with self.assertRaises(probe.ProbeError):
            probe.close([1.0, 2.0], [1.0], 'x')
        with self.assertRaises(probe.ProbeError):
            probe.close('1', 1, 'x')
        with self.assertRaises(probe.ProbeError):
            probe.close(1.0, 1.0 + 1e-8, 'x')

    def test_comparison_tolerance_is_inclusive(self):
        probe.close(0.0, probe.ABS_TOL, 'x')
        probe.close(1.0, 1.0 + 1e-12, 'x')

    def run_parity(self, parity):
        self.swap('aletheia_parity', lambda root: parity)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            return probe.main(['--check', '--aletheia-root', 'unused'])

    def test_parity_replay_must_match(self):
        good = {'schur_pushforward_matches': True, 'krein_inertia_plus_zero_minus': [27, 0, 27]}
        self.assertEqual(self.run_parity(good), 0)
        self.assertEqual(self.run_parity(dict(good, schur_pushforward_matches=False)), 1)
        self.assertEqual(self.run_parity(dict(good, krein_inertia_plus_zero_minus=[27, 27, 0])), 1)

    def test_mirror_ledger_refuses_amplitudes_outside_the_unit_interval(self):
        for t in (Fraction(-1, 4), Fraction(5, 4)):
            with self.assertRaises(probe.ProbeError):
                probe.mirror_mode_ledger(t)

    def run_continuum_replay(self, replay):
        self.swap('continuum_parity', lambda root: replay)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            return probe.main(['--check', '--continuum-root', 'unused'])

    def test_continuum_replay_must_match(self):
        self.assertEqual(self.run_continuum_replay({'cases': 5, 'shares_match': True}), 0)
        self.assertEqual(self.run_continuum_replay({'cases': 5, 'shares_match': False}), 1)
        self.assertEqual(self.run_continuum_replay({'cases': 4, 'shares_match': True}), 1)

    def test_continuum_replay_compares_every_share(self):
        body = ("from fractions import Fraction\n"
                "def ledger(t, c, s):\n"
                "    p = (1 - t * t) / (1 + t * t)\n"
                "    return {'wave_share': Fraction(0), 'amplitude_share': p * p, 'record_share': RECORD}\n")
        for record, expected in (('1 - p * p', True), ('Fraction(0)', False)):
            with tempfile.TemporaryDirectory() as root:
                study = Path(root) / 'studies' / 'observer-capture-double-slit'
                study.mkdir(parents=True)
                (study / 'capture_verifier.py').write_text(body.replace('RECORD', record), encoding='utf-8')
                self.assertEqual(probe.continuum_parity(root), {'cases': 5, 'shares_match': expected})


if __name__ == '__main__':
    unittest.main()
