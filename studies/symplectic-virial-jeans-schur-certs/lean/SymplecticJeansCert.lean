prelude
import Init.Data.Int.Lemmas
import Init.RCases

/- Integer arithmetic from signed differences. We avoid extensionality even
   in the arithmetic lemmas used by the polynomial proofs. -/
namespace Exact

set_option Elab.async false
set_option linter.unusedSimpArgs false

theorem natAssoc (x y z : Nat) : x * y * z = x * (y * z) := by
  induction z with
  | zero => rfl
  | succ z ih => rw [Nat.mul_succ, ih, Nat.mul_succ, Nat.mul_add]

theorem natDist (x y z : Nat) : (x + y) * z = x*z + y*z := by
  rw [Nat.mul_comm, Nat.mul_add, Nat.mul_comm z, Nat.mul_comm z]

abbrev diff := Int.subNatNat

theorem diffZero (a : Nat) : diff a 0 = Int.ofNat a := by
  unfold diff Int.subNatNat
  rw [Nat.zero_sub]
  rfl

theorem zeroDiff (a : Nat) : diff 0 a = -Int.ofNat a := by
  cases a <;> rfl

theorem diffStep (a b : Nat) : diff (a+1) (b+1) = diff a b := by
  unfold diff Int.subNatNat
  rw [Nat.succ_sub_succ, Nat.succ_sub_succ]

theorem shift (a b k : Nat) : diff (a+k) (b+k) = diff a b := by
  induction k with
  | zero => rfl
  | succ k ih => exact (diffStep _ _).trans ih

theorem repr (x : Int) : ∃ a b, x = diff a b := by
  cases x with
  | ofNat a => exact ⟨a, 0, (diffZero a).symm⟩
  | negSucc b => exact ⟨0, b+1, rfl⟩

theorem addComm (x y : Int) : x+y = y+x := by
  cases x with
  | ofNat a =>
    cases y with
    | ofNat b => exact congrArg Int.ofNat (Nat.add_comm a b)
    | negSucc _ => rfl
  | negSucc a =>
    cases y with
    | ofNat _ => rfl
    | negSucc b => exact congrArg (fun t => Int.negSucc (t+1)) (Nat.add_comm a b)

theorem zeroAdd (x : Int) : 0+x = x := (addComm _ _).trans (Int.add_zero x)

theorem diffNeg (a b : Nat) : -diff a b = diff b a := by
  induction a generalizing b with
  | zero => rw [zeroDiff, diffZero, Int.neg_neg]
  | succ a ih =>
    cases b with
    | zero => rw [diffZero, zeroDiff]
    | succ b => rw [diffStep, diffStep, ih]

theorem diffPlus (a b c d : Nat) :
    diff a b + diff c d = diff (a+c) (b+d) := by
  induction a generalizing b with
  | succ a ih =>
    cases b with
    | succ b => rw [diffStep, Nat.succ_add, Nat.succ_add, diffStep, ih]
    | zero =>
      rw [diffZero, Nat.zero_add]
      clear ih
      induction c generalizing d with
      | zero =>
        cases d with
        | zero => rw [diffZero, diffZero]; rfl
        | succ d => rfl
      | succ c hc =>
        cases d with
        | zero => rw [diffZero, diffZero]; rfl
        | succ d => rw [diffStep, hc]; exact (diffStep (a+1+c) d).symm
  | zero =>
    rw [Nat.zero_add]
    induction c generalizing d with
    | succ c hc =>
      cases d with
      | zero =>
        rw [diffZero]
        cases b with
        | zero => rw [diffZero, diffZero]; exact zeroAdd _
        | succ b => rfl
      | succ d => rw [diffStep, hc]; exact (diffStep c (b+d)).symm
    | zero =>
      cases b with
      | zero => change (0 : Int) + _ = _; rw [zeroAdd, Nat.zero_add]
      | succ b =>
        cases d with
        | zero => rfl
        | succ d => rw [Nat.succ_add]; rfl

theorem addAssoc (x y z : Int) : x+y+z = x+(y+z) := by
  obtain ⟨a,b,rfl⟩ := repr x
  obtain ⟨c,d,rfl⟩ := repr y
  obtain ⟨e,f,rfl⟩ := repr z
  rw [diffPlus, diffPlus, diffPlus, diffPlus, Nat.add_assoc, Nat.add_assoc]

theorem addSwap (x y z : Int) : x+(y+z) = y+(x+z) := by
  rw [← addAssoc, addComm x y, addAssoc]

theorem cancel (x : Int) : x + -x = 0 := by
  obtain ⟨a,b,rfl⟩ := repr x
  rw [diffNeg, diffPlus, Nat.add_comm b a]
  have h := shift 0 0 (a+b)
  rw [Nat.zero_add] at h
  exact h

theorem mulComm (x y : Int) : x*y = y*x := by
  cases x with
  | ofNat a =>
    cases y with
    | ofNat b => exact congrArg Int.ofNat (Nat.mul_comm a b)
    | negSucc b => exact congrArg Int.negOfNat (Nat.mul_comm a (b+1))
  | negSucc a =>
    cases y with
    | ofNat b => exact congrArg Int.negOfNat (Nat.mul_comm (a+1) b)
    | negSucc b => exact congrArg Int.ofNat (Nat.mul_comm (a+1) (b+1))

theorem negMul (x y : Int) : (-x)*y = -(x*y) := by
  cases x with
  | ofNat a =>
    cases a with
    | zero => change -(0:Int)*y = -(0*y); rw [Int.neg_zero, mulComm, Int.mul_zero, Int.neg_zero]
    | succ a =>
      cases y with
      | ofNat b => rfl
      | negSucc b => exact (Int.neg_neg (Int.ofNat ((a+1)*(b+1)))).symm
  | negSucc a =>
    cases y with
    | ofNat b => exact (Int.neg_neg (Int.ofNat ((a+1)*b))).symm
    | negSucc b => rfl

theorem mulNeg (x y : Int) : x*(-y) = -(x*y) := by
  rw [mulComm, negMul, mulComm]

theorem mulNat (a b k : Nat) : diff a b * Int.ofNat k = diff (a*k) (b*k) := by
  induction a generalizing b with
  | zero => rw [zeroDiff, Nat.zero_mul, zeroDiff, negMul]; rfl
  | succ a ih =>
    cases b with
    | zero => rw [diffZero, Nat.zero_mul, diffZero]; rfl
    | succ b => rw [diffStep, Nat.succ_mul, Nat.succ_mul, shift, ih]

theorem mulDiff (a b c d : Nat) :
    diff a b * diff c d = diff (a*c+b*d) (b*c+a*d) := by
  induction c generalizing d with
  | zero =>
    rw [zeroDiff, mulNeg, mulNat, diffNeg, Nat.mul_zero, Nat.mul_zero,
        Nat.zero_add, Nat.zero_add]
  | succ c ih =>
    cases d with
    | zero => rw [diffZero, mulNat, Nat.mul_zero, Nat.mul_zero]; rfl
    | succ d =>
      rw [diffStep, ih, Nat.mul_succ, Nat.mul_succ, Nat.mul_succ, Nat.mul_succ]
      have shuffle (w x y z : Nat) : w+x+(y+z) = w+y+(x+z) := by
        rw [Nat.add_assoc, Nat.add_assoc w y, Nat.add_left_comm x]
      rw [shuffle, shuffle (b*c), Nat.add_comm b a, shift]

theorem mulAssoc (x y z : Int) : x*y*z = x*(y*z) := by
  obtain ⟨a,b,rfl⟩ := repr x
  obtain ⟨c,d,rfl⟩ := repr y
  obtain ⟨e,f,rfl⟩ := repr z
  simp only [mulDiff, natDist, Nat.mul_add, natAssoc, Nat.add_assoc,
    Nat.add_comm, Nat.add_left_comm, -eq_self] <;> rfl

theorem mulSwap (x y z : Int) : x*(y*z) = y*(x*z) := by
  rw [← mulAssoc, mulComm x y, mulAssoc]

theorem dist (x y z : Int) : x*(y+z) = x*y+x*z := by
  obtain ⟨a,b,rfl⟩ := repr x
  obtain ⟨c,d,rfl⟩ := repr y
  obtain ⟨e,f,rfl⟩ := repr z
  simp only [diffPlus, mulDiff, Nat.mul_add, Nat.add_assoc,
    Nat.add_comm, Nat.add_left_comm, -eq_self] <;> rfl

theorem distR (x y z : Int) : (x+y)*z = x*z+y*z := by
  rw [mulComm, dist, mulComm z, mulComm z]

theorem mulOne (x : Int) : x*1 = x := by
  obtain ⟨a,b,rfl⟩ := repr x
  change diff a b * Int.ofNat 1 = _
  rw [mulNat, Nat.mul_one, Nat.mul_one]

theorem oneMul (x : Int) : 1*x = x := (mulComm _ _).trans (mulOne x)

theorem zeroMul (x : Int) : 0*x = 0 := (mulComm _ _).trans (Int.mul_zero x)

theorem addCancel {x y t : Int} (h : x+t = y+t) : x = y := by
  have e := congrArg (fun z => z + -t) h
  change x+t + -t = y+t + -t at e
  rw [addAssoc, addAssoc, cancel, Int.add_zero, Int.add_zero] at e
  exact e

/- Separate signs before sorting monomials. Closing reflexive equalities
   directly keeps simplification of propositions out of the proof. -/
structure Split (x p n : Int) : Prop where
  eqn : x+n = p

theorem atom (x : Int) : Split x x 0 := ⟨Int.add_zero x⟩

theorem minus {x p n : Int} (h : Split x p n) : Split (-x) n p := by
  constructor
  rw [← h.eqn, ← addAssoc, addComm (-x), cancel, zeroAdd]

theorem plus {x y p q n m : Int} (a : Split x p n) (b : Split y q m) :
    Split (x+y) (p+q) (n+m) := by
  constructor
  rw [← a.eqn, ← b.eqn, addAssoc, addAssoc x n, addSwap y]

theorem negateSum (x y : Int) : -(x+y) = -x + -y := by
  apply addCancel (t := x+y)
  rw [addComm (-(x+y)), cancel, addAssoc, addSwap (-y), addComm (-y),
      cancel, Int.add_zero, addComm, cancel]

theorem balance {x y p q n m : Int} (a : Split x p n) (b : Split y q m)
    (h : p+m = q+n) : x = y := by
  rw [← a.eqn, ← b.eqn, addAssoc, addAssoc, addComm m] at h
  exact addCancel h

theorem border (t l q : Int) :
    q + t*t - (t*l+t*l) = (q-l*l)+(t-l)*(t-l) := by
      simp only [Int.sub_eq_add_neg, dist, distR, negMul, mulNeg, negateSum, Int.neg_neg, -eq_self]
      apply balance
      all_goals repeat first | apply plus | apply minus | apply atom
      simp only [Int.add_zero, zeroAdd, oneMul, mulOne, mulAssoc, mulComm, mulSwap,
        addAssoc, addComm, addSwap, -eq_self] <;> rfl

theorem posIff (x : Int) : 0 < x ↔ ∃ n : Nat, x = Int.ofNat (n+1) := by
  change Int.NonNeg (x - 1) ↔ _
  constructor
  · intro h
    have hx : x-1+1 = x := by rw [Int.sub_eq_add_neg, addAssoc, addComm (-1), cancel, Int.add_zero]
    have aux : ∀ y : Int, Int.NonNeg y → ∃ n, y = Int.ofNat n := by
      intro y hy
      cases hy with | mk n => exact ⟨n,rfl⟩
    obtain ⟨n, hn⟩ := aux _ h
    exact ⟨n,hx.symm.trans (congrArg (fun t => t+1) hn)⟩
  · rintro ⟨n,rfl⟩
    change Int.NonNeg (Int.ofNat n + 1 - 1)
    rw [Int.sub_eq_add_neg, addAssoc, cancel, Int.add_zero]
    constructor

theorem nonnegIff (x : Int) : 0 ≤ x ↔ ∃ n, x = Int.ofNat n := by
  change Int.NonNeg (x+0) ↔ _
  rw [Int.add_zero]
  constructor
  · intro h
    cases h with | mk n => exact ⟨n,rfl⟩
  · rintro ⟨n,rfl⟩
    constructor

theorem positiveNe {x : Int} (h : 0 < x) : x ≠ 0 := by
  obtain ⟨n,rfl⟩ := (posIff x).mp h
  intro e
  cases e

theorem weak {x : Int} (h : 0 < x) : 0 ≤ x := by
  obtain ⟨n,rfl⟩ := (posIff x).mp h
  exact (nonnegIff _).mpr ⟨_,rfl⟩

theorem splitSign (x : Int) : 0 < x ∨ x = 0 ∨ 0 < -x := by
  cases x with
  | ofNat n =>
    cases n with
    | zero => exact .inr (.inl rfl)
    | succ k => exact .inl ((posIff _).mpr ⟨k,rfl⟩)
  | negSucc k => exact .inr (.inr ((posIff _).mpr ⟨k,rfl⟩))

theorem incompatible {x : Int} (h : 0 ≤ x) (g : 0 < -x) : False := by
  obtain ⟨n,rfl⟩ := (nonnegIff _).mp h
  obtain ⟨m,e⟩ := (posIff _).mp g
  cases n <;> cases e

theorem positiveOfNe {x : Int} (h : 0 ≤ x) (g : x ≠ 0) : 0 < x := by
  rcases splitSign x with hp | he | hn
  · exact hp
  · exact False.elim (g he)
  · exact False.elim (incompatible h hn)

theorem nnAdd {x y : Int} (h : 0 ≤ x) (g : 0 ≤ y) : 0 ≤ x+y := by
  obtain ⟨n,rfl⟩ := (nonnegIff _).mp h
  obtain ⟨m,rfl⟩ := (nonnegIff _).mp g
  exact (nonnegIff _).mpr ⟨n+m,rfl⟩

theorem posAdd {x y : Int} (h : 0 ≤ x) (g : 0 < y) : 0 < x+y := by
  obtain ⟨n,rfl⟩ := (nonnegIff _).mp h
  obtain ⟨m,rfl⟩ := (posIff _).mp g
  exact (posIff _).mpr ⟨n+m,rfl⟩

theorem nnMul {x y : Int} (h : 0 ≤ x) (g : 0 ≤ y) : 0 ≤ x*y := by
  obtain ⟨n,rfl⟩ := (nonnegIff _).mp h
  obtain ⟨m,rfl⟩ := (nonnegIff _).mp g
  exact (nonnegIff _).mpr ⟨n*m,rfl⟩

theorem posMul {x y : Int} (h : 0 < x) (g : 0 < y) : 0 < x*y := by
  obtain ⟨n,rfl⟩ := (posIff _).mp h
  obtain ⟨m,rfl⟩ := (posIff _).mp g
  exact (posIff _).mpr ⟨(n+1)*m+n,rfl⟩

theorem sqNonneg (x : Int) : 0 ≤ x*x := by
  cases x with
  | ofNat n => exact (nonnegIff _).mpr ⟨n*n,rfl⟩
  | negSucc n => exact (nonnegIff _).mpr ⟨(n+1)*(n+1),rfl⟩

theorem sqPos {x : Int} (h : x ≠ 0) : 0 < x*x := by
  rcases splitSign x with hp | he | hn
  · exact posMul hp hp
  · exact False.elim (h he)
  · have g := posMul hn hn
    rw [negMul, mulNeg, Int.neg_neg] at g
    exact g

theorem unscale {p x : Int} (hp : 0 < p) (h : 0 ≤ p*x) : 0 ≤ x := by
  rcases splitSign x with a | b | c
  · exact weak a
  · rw [b]; exact (nonnegIff _).mpr ⟨0,rfl⟩
  · exact False.elim (incompatible h (mulNeg p x ▸ posMul hp c))

theorem unscaleStrict {p x : Int} (hp : 0 < p) (h : 0 < p*x) : 0 < x := by
  apply positiveOfNe (unscale hp (weak h))
  intro he
  rw [he, Int.mul_zero] at h
  exact positiveNe h rfl

theorem difference (x y : Int) : x < y ↔ 0 < y-x := by
  change Int.NonNeg (y-(x+1)) ↔ Int.NonNeg (y-x-1)
  rw [Int.sub_eq_add_neg, negateSum, ← addAssoc]
  exact Iff.rfl

theorem negative (x : Int) : x < 0 ↔ 0 < -x := by
  have h := difference x 0
  rw [Int.sub_eq_add_neg, zeroAdd] at h
  exact h

/- Laplace expansion of D - 1 aᵀ. Every permutation term of D - u uᵀ
   uses each selected index twice, so this also handles nonsquare a. -/
def det2 (a b c d : Int) := a*d-b*c

def det3 (a b c d e f g h i : Int) :=
  a*det2 e f h i - b*det2 d f g i + c*det2 d e g h

def det4 (a b c d e f g h i j k l m n o p : Int) :=
  a*det3 f g h j k l n o p - b*det3 e g h i k l m o p +
  c*det3 e f h i j l m n p - d*det3 e f g i j k m n o

theorem symmetricTwo (a b u v : Int) :
    det2 a (-(u*v))
         (-(v*u)) b =
    det2 a (-(v*v))
         (-(u*u)) b := by
  simp only [det2, Int.sub_eq_add_neg, dist, distR, negateSum, negMul, mulNeg,
    Int.neg_neg, mulAssoc, mulComm, mulSwap, -eq_self] <;> rfl

theorem symmetricThree (a b c u v w : Int) :
    det3 a (-(u*v)) (-(u*w))
         (-(v*u)) b (-(v*w))
         (-(w*u)) (-(w*v)) c =
    det3 a (-(v*v)) (-(w*w))
         (-(u*u)) b (-(w*w))
         (-(u*u)) (-(v*v)) c := by
  simp only [det3, det2, Int.sub_eq_add_neg, dist, distR, negateSum, negMul, mulNeg,
    Int.neg_neg, mulAssoc, mulComm, mulSwap, -eq_self] <;> rfl

theorem symmetricFour (a b c d u v w r : Int) :
    det4 a (-(u*v)) (-(u*w)) (-(u*r))
         (-(v*u)) b (-(v*w)) (-(v*r))
         (-(w*u)) (-(w*v)) c (-(w*r))
         (-(r*u)) (-(r*v)) (-(r*w)) d =
    det4 a (-(v*v)) (-(w*w)) (-(r*r))
         (-(u*u)) b (-(w*w)) (-(r*r))
         (-(u*u)) (-(v*v)) c (-(r*r))
         (-(u*u)) (-(v*v)) (-(w*w)) d := by
  simp only [det4, det3, det2, Int.sub_eq_add_neg, dist, distR, negateSum, negMul, mulNeg,
    Int.neg_neg, mulAssoc, mulComm, mulSwap, -eq_self] <;> rfl

theorem jeansTwo (x y a b : Int) :
    det2 (x-a) (-b) (-a) (y-b) = x*y - (a*y + b*x) := by
  unfold det2
  simp only [Int.sub_eq_add_neg, dist, distR, negMul, mulNeg, negateSum, Int.neg_neg, -eq_self]
  apply balance
  all_goals repeat first | apply plus | apply minus | apply atom
  simp only [Int.add_zero, zeroAdd, oneMul, mulOne, mulAssoc, mulComm, mulSwap,
    addAssoc, addComm, addSwap, -eq_self] <;> rfl

/- The two fractions are 1/2 and (n+δ)/(2n). -/
theorem perturbedPair (n δ : Int) :
    det2 (2-1) (-(n+δ)) (-1) (2*n-(n+δ)) = -(2*δ) := by
  rw [jeansTwo]
  simp only [show (2:Int) = 1+1 from rfl, Int.sub_eq_add_neg, dist, distR, negateSum, oneMul, mulOne, -eq_self]
  apply balance
  all_goals repeat first | apply plus | apply minus | apply atom
  simp only [Int.add_zero, zeroAdd, mulComm, addAssoc, addComm, addSwap, -eq_self] <;> rfl

theorem jeansThree (x y z a b c : Int) :
    det3 (x-a) (-b) (-c) (-a) (y-b) (-c) (-a) (-b) (z-c) =
      x*y*z - (a*y*z + b*x*z + c*x*y) := by
  unfold det3
  rw [jeansTwo]
  unfold det2
  simp only [Int.sub_eq_add_neg, dist, distR, negMul, mulNeg, negateSum, Int.neg_neg, -eq_self]
  apply balance
  all_goals repeat first | apply plus | apply minus | apply atom
  simp only [Int.add_zero, zeroAdd, oneMul, mulOne, mulAssoc, mulComm, mulSwap,
    addAssoc, addComm, addSwap, -eq_self] <;> rfl

theorem cofactorB (a c d z w : Int) :
    det3 (-a) (-c) (-d) (-a) (z-c) (-d) (-a) (-c) (w-d) =
    -(a*z*w) := by
  unfold det3 det2
  simp only [Int.sub_eq_add_neg, dist, distR, negMul, mulNeg, negateSum, Int.neg_neg, -eq_self]
  apply balance
  all_goals repeat first | apply plus | apply minus | apply atom
  simp only [Int.add_zero, zeroAdd, oneMul, mulOne, mulAssoc, mulComm, mulSwap,
    addAssoc, addComm, addSwap, -eq_self] <;> rfl

theorem cofactorC (a b d y w : Int) :
    det3 (-a) (y-b) (-d) (-a) (-b) (-d) (-a) (-b) (w-d) =
    a*y*w := by
  unfold det3 det2
  simp only [Int.sub_eq_add_neg, dist, distR, negMul, mulNeg, negateSum, Int.neg_neg, -eq_self]
  apply balance
  all_goals repeat first | apply plus | apply minus | apply atom
  simp only [Int.add_zero, zeroAdd, oneMul, mulOne, mulAssoc, mulComm, mulSwap,
    addAssoc, addComm, addSwap, -eq_self] <;> rfl

theorem cofactorD (a b c y z : Int) :
    det3 (-a) (y-b) (-c) (-a) (-b) (z-c) (-a) (-b) (-c) =
    -(a*y*z) := by
  unfold det3 det2
  simp only [Int.sub_eq_add_neg, dist, distR, negMul, mulNeg, negateSum, Int.neg_neg, -eq_self]
  apply balance
  all_goals repeat first | apply plus | apply minus | apply atom
  simp only [Int.add_zero, zeroAdd, oneMul, mulOne, mulAssoc, mulComm, mulSwap,
    addAssoc, addComm, addSwap, -eq_self] <;> rfl

theorem jeansFour (x y z w a b c d : Int) :
    det4 (x-a) (-b) (-c) (-d) (-a) (y-b) (-c) (-d)
         (-a) (-b) (z-c) (-d) (-a) (-b) (-c) (w-d) =
      x*y*z*w - (a*y*z*w + b*x*z*w + c*x*y*w + d*x*y*z) := by
  unfold det4
  rw [jeansThree, cofactorB, cofactorC, cofactorD]
  simp only [Int.sub_eq_add_neg, dist, distR, negMul, mulNeg, negateSum, Int.neg_neg, -eq_self]
  apply balance
  all_goals repeat first | apply plus | apply minus | apply atom
  simp only [Int.add_zero, zeroAdd, oneMul, mulOne, mulAssoc, mulComm, mulSwap,
    addAssoc, addComm, addSwap, -eq_self] <;> rfl

/- P = ∏ d, A/P = ∑ a/d. The same recurrence with d = c²
   gives the effective squared Jeans threshold. -/
theorem thresholdStep (p a d b : Int) :
    (a*d+p*b)*p - a*(p*d) = p*p*b := by
      simp only [Int.sub_eq_add_neg, dist, distR, negMul, mulNeg, negateSum, Int.neg_neg, -eq_self]
      apply balance
      all_goals repeat first | apply plus | apply minus | apply atom
      simp only [Int.add_zero, zeroAdd, oneMul, mulOne, mulAssoc, mulComm, mulSwap,
        addAssoc, addComm, addSwap, -eq_self] <;> rfl

theorem thresholdRises {p b : Int} (a d : Int) (hp : 0 < p) (hb : 0 < b) :
    a*(p*d) < (a*d+p*b)*p := by
  apply (difference _ _).mpr
  rw [thresholdStep]
  exact posMul (posMul hp hp) hb

theorem marginFalls {p b : Int} (a d : Int) (hp : 0 < p) (hb : 0 < b) :
    (p*d-(a*d+p*b))*p < (p-a)*(p*d) := by
  apply (difference _ _).mpr
  rw [show (p-a)*(p*d)-(p*d-(a*d+p*b))*p = p*p*b by
    simp only [Int.sub_eq_add_neg, dist, distR, negMul, mulNeg, negateSum, Int.neg_neg, -eq_self]
    apply balance
    all_goals repeat first | apply plus | apply minus | apply atom
    simp only [Int.add_zero, zeroAdd, oneMul, mulOne, mulAssoc, mulComm, mulSwap,
      addAssoc, addComm, addSwap, -eq_self] <;> rfl]
  exact posMul (posMul hp hp) hb

abbrev Rows := List (Int × Int)

inductive Medium : Rows → Int → Int → Prop where
  | empty : Medium [] 1 0
  | step {rows p a d b} : Medium rows p a → 0 < d → 0 ≤ b →
      Medium ((d,b)::rows) (p*d) (a*d+p*b)

/- e = xᵢ², l = uᵢ xᵢ. This encoding allows b = uᵢ² to be nonsquare
   and keeps the uncoupled coordinates when b = 0. T is the diagonal
   energy, L is the projection onto u. -/
inductive Direction : Rows → Int → Int → Prop where
  | empty : Direction [] 0 0
  | step {rows t s d b e l} : Direction rows t s → 0 ≤ e → l*l = b*e →
      Direction ((d,b)::rows) (t+d*e) (s+l)

theorem coordinate (x u : Int) (d : Int) {rows t s} (h : Direction rows t s) :
    Direction ((d,u*u)::rows) (t+d*(x*x)) (s+u*x) :=
  .step h (sqNonneg x) (by simp only [dist, mulAssoc, mulComm, mulSwap, -eq_self] <;> rfl)

theorem productPos {rows p a} (h : Medium rows p a) : 0 < p := by
  induction h with
  | empty => exact (posIff _).mpr ⟨0,rfl⟩
  | step _ hd _ ih => exact posMul ih hd

theorem sumNonneg {rows p a} (h : Medium rows p a) : 0 ≤ a := by
  induction h with
  | empty => exact (nonnegIff _).mpr ⟨0,rfl⟩
  | step h hd hb ih =>
    exact nnAdd (nnMul ih (weak hd)) (nnMul (weak (productPos h)) hb)

theorem diagonalNonneg {rows p a t s} (h : Medium rows p a)
    (v : Direction rows t s) : 0 ≤ t := by
  induction h generalizing t s with
  | empty => cases v; exact (nonnegIff _).mpr ⟨0,rfl⟩
  | step _ hd _ ih =>
    cases v with
    | step w he _ => exact nnAdd (ih w) (nnMul (weak hd) he)

theorem activeCoordinate {rows p a t s d e} (h : Medium rows p a)
    (v : Direction rows t s) (hd : 0 < d) (he : 0 < e) : 0 < t+d*e :=
  posAdd (diagonalNonneg h v) (posMul hd he)

theorem retainPositive {t d e : Int} (ht : 0 < t) (hd : 0 < d) (he : 0 ≤ e) :
    0 < t+d*e := by
  rw [addComm]
  exact posAdd (nnMul (weak hd) he) ht

def form (t s : Int) := t-s*s

theorem transverse {rows p a t s} (h : Medium rows p a)
    (v : Direction rows t s) (ne : t ≠ 0) (orth : s = 0) : 0 < form t s := by
  unfold form
  rw [orth, Int.mul_zero, Int.sub_eq_add_neg, Int.neg_zero, Int.add_zero]
  exact positiveOfNe (diagonalNonneg h v) ne

/- Coordinates r,s on an independent two-plane give projection r*x+s*y.
   Pick a nonzero pair annihilating it, even if both projections vanish. -/
theorem zeroCases (x : Int) : x = 0 ∨ x ≠ 0 :=
  Decidable.byCases (fun h => .inl h) (fun h => .inr h)

theorem kernelPair (x y : Int) :
    ∃ r s : Int, (r ≠ 0 ∨ s ≠ 0) ∧ r*x+s*y = 0 := by
  rcases zeroCases x with h | h
  · exact ⟨1,0,.inl (positiveNe ((posIff _).mpr ⟨0,rfl⟩)), by rw [h, zeroMul]; rfl⟩
  · refine ⟨-y,x,.inr h,?_⟩
    rw [negMul, mulComm y, addComm, cancel]

def NoPlane (rows : Rows) :=
  ∀ (x y : Int) (t : Int → Int → Int),
    (∀ r s, (r ≠ 0 ∨ s ≠ 0) →
      Direction rows (t r s) (r*x+s*y) ∧ t r s ≠ 0) →
    ∃ r s, (r ≠ 0 ∨ s ≠ 0) ∧ 0 < form (t r s) (r*x+s*y)

theorem atMostOne {rows p a} (h : Medium rows p a) : NoPlane rows := by
  intro x y t plane
  obtain ⟨r,s,ne,k⟩ := kernelPair x y
  obtain ⟨v,n⟩ := plane r s ne
  exact ⟨r,s,ne,transverse h v n k⟩

def cost (t s z : Int) := t - (z*s+z*s)

theorem squareResidual (d b e l z : Int) (link : l*l = b*e) :
    b * (d * cost (d*e) l z + b*(z*z)) = (d*l-b*z)*(d*l-b*z) := by
  unfold cost
  have he : b*(d*(d*e-(z*l+z*l))+b*(z*z)) =
      d*d*(b*e) - (d*b*z*l+d*b*z*l) + b*b*z*z := by
        simp only [Int.sub_eq_add_neg, dist, distR, negMul, mulNeg, negateSum, Int.neg_neg, -eq_self]
        apply balance
        all_goals repeat first | apply plus | apply minus | apply atom
        simp only [Int.add_zero, zeroAdd, oneMul, mulOne, mulAssoc, mulComm, mulSwap,
          addAssoc, addComm, addSwap, -eq_self] <;> rfl
  rw [he, ← link]
  simp only [Int.sub_eq_add_neg, dist, distR, negMul, mulNeg, negateSum, Int.neg_neg, -eq_self]
  apply balance
  all_goals repeat first | apply plus | apply minus | apply atom
  simp only [Int.add_zero, zeroAdd, oneMul, mulOne, mulAssoc, mulComm, mulSwap,
    addAssoc, addComm, addSwap, -eq_self] <;> rfl

theorem component {d b e l : Int} (hd : 0 < d) (hb : 0 ≤ b)
    (he : 0 ≤ e) (link : l*l = b*e) (z : Int) :
    0 ≤ d * cost (d*e) l z + b*(z*z) := by
  rcases zeroCases b with h | h
  · rw [h, zeroMul] at link
    have hl : l = 0 := by
      rcases zeroCases l with g | g
      · exact g
      · exact False.elim (positiveNe (sqPos g) link)
    rw [hl, h, zeroMul, Int.add_zero, show cost (d*e) 0 z = d*e by simp only [cost, Int.mul_zero, zeroMul, Int.add_zero, Int.sub_eq_add_neg, Int.neg_zero, -eq_self] <;> rfl]
    exact nnMul (weak hd) (nnMul (weak hd) he)
  · apply unscale (positiveOfNe hb h)
    rw [squareResidual d b e l z link]
    exact sqNonneg _

theorem schurStep (p a d b t s e l z : Int) :
    p*d * cost (t+d*e) (s+l) z + (a*d+p*b)*(z*z) =
    d*(p * cost t s z + a*(z*z)) + p*(d * cost (d*e) l z + b*(z*z)) := by
  unfold cost
  simp only [Int.sub_eq_add_neg, dist, distR, negMul, mulNeg, negateSum, Int.neg_neg, -eq_self]
  apply balance
  all_goals repeat first | apply plus | apply minus | apply atom
  simp only [Int.add_zero, zeroAdd, oneMul, mulOne, mulAssoc, mulComm, mulSwap,
    addAssoc, addComm, addSwap, -eq_self] <;> rfl

theorem residual {rows p a t s} (h : Medium rows p a)
    (v : Direction rows t s) (z : Int) : 0 ≤ p * cost t s z + a*(z*z) := by
  induction h generalizing t s with
  | empty =>
    cases v
    rw [show 1 * cost 0 0 z + 0*(z*z) = 0 by simp only [cost, Int.mul_zero, zeroMul, Int.add_zero, Int.sub_eq_add_neg, Int.neg_zero, -eq_self] <;> rfl]
    exact (nonnegIff _).mpr ⟨0,rfl⟩
  | step h hd hb ih =>
    cases v with
    | step w he link =>
      rw [schurStep]
      exact nnAdd (nnMul (weak hd) (ih w))
        (nnMul (weak (productPos h)) (component hd hb he link z))

theorem schurBorder (p a t s z : Int) :
    p * (form t s + (z-s)*(z-s)) =
    (p * cost t s z + a*(z*z)) + (p-a)*(z*z) := by
  unfold form cost
  simp only [Int.sub_eq_add_neg, dist, distR, negMul, mulNeg, negateSum, Int.neg_neg, -eq_self]
  apply balance
  all_goals repeat first | apply plus | apply minus | apply atom
  simp only [Int.add_zero, zeroAdd, oneMul, mulOne, mulAssoc, mulComm, mulSwap,
    addAssoc, addComm, addSwap, -eq_self] <;> rfl

theorem schurForm (p a t s : Int) :
    p * form t s = (p * cost t s s + a*(s*s)) + (p-a)*(s*s) := by
  unfold form cost
  simp only [Int.sub_eq_add_neg, dist, distR, negMul, mulNeg, negateSum, Int.neg_neg, -eq_self]
  apply balance
  all_goals repeat first | apply plus | apply minus | apply atom
  simp only [Int.add_zero, zeroAdd, oneMul, mulOne, mulAssoc, mulComm, mulSwap,
    addAssoc, addComm, addSwap, -eq_self] <;> rfl

theorem scaleDirection {rows t s} (v : Direction rows t s) (r : Int) :
    Direction rows (r*r*t) (r*s) := by
  induction v with
  | empty =>
    rw [Int.mul_zero, Int.mul_zero]
    exact .empty
  | @step rows t s d b e l _ he link ih =>
    rw [show r*r*(t+d*e) = r*r*t+d*(r*r*e) by simp only [dist, mulAssoc, mulComm, mulSwap, -eq_self] <;> rfl, dist r s]
    apply Direction.step ih (nnMul (sqNonneg r) he)
    rw [show r*l*(r*l) = r*r*(l*l) by simp only [dist, mulAssoc, mulComm, mulSwap, -eq_self] <;> rfl, link]
    simp only [dist, mulAssoc, mulComm, mulSwap, -eq_self] <;> rfl

/- The vector P D⁻¹u has T = P A, L = A. -/
theorem witness {rows p a} (h : Medium rows p a) : Direction rows (p*a) a := by
  induction h with
  | empty => exact .empty
  | @step rows p a d b _ _ hb ih =>
    rw [show p*d*(a*d+p*b) = d*d*(p*a)+d*(p*p*b) by simp only [dist, mulAssoc, mulComm, mulSwap, -eq_self] <;> rfl, mulComm a d]
    exact .step (scaleDirection ih d) (nnMul (sqNonneg p) hb) (by simp only [dist, mulAssoc, mulComm, mulSwap, -eq_self] <;> rfl)

theorem witnessValue (p a : Int) : form (p*a) a = a*(p-a) := by
  unfold form
  simp only [Int.sub_eq_add_neg, dist, distR, negMul, mulNeg, negateSum, Int.neg_neg, -eq_self]
  apply balance
  all_goals repeat first | apply plus | apply minus | apply atom
  simp only [Int.add_zero, zeroAdd, oneMul, mulOne, mulAssoc, mulComm, mulSwap,
    addAssoc, addComm, addSwap, -eq_self] <;> rfl

def Positive (rows : Rows) :=
  ∀ {t s}, Direction rows t s → t ≠ 0 → 0 < form t s

def Nonnegative (rows : Rows) :=
  ∀ {t s}, Direction rows t s → 0 ≤ form t s

def Marginal (rows : Rows) :=
  Nonnegative rows ∧ ∃ t s, Direction rows t s ∧ t ≠ 0 ∧ form t s = 0

def SingleUnstable (rows : Rows) :=
  NoPlane rows ∧ ∃ t s, Direction rows t s ∧ t ≠ 0 ∧ form t s < 0

theorem stable {rows p a} (h : Medium rows p a) (g : 0 < p-a) :
    Positive rows := by
  intro t s v ne
  rcases zeroCases s with hs | hs
  · exact transverse h v ne hs
  · apply unscaleStrict (productPos h)
    rw [schurForm p a]
    exact posAdd (residual h v s) (posMul g (sqPos hs))

theorem semidefinite {rows p a} (h : Medium rows p a) (g : 0 ≤ p-a) :
    Nonnegative rows := by
  intro t s v
  apply unscale (productPos h)
  rw [schurForm p a]
  exact nnAdd (residual h v s) (nnMul g (sqNonneg s))

theorem critical {rows p a} (h : Medium rows p a) (g : p-a = 0) :
    Marginal rows := by
  have eq : p = a := by
    have he := congrArg (fun z => z+a) g
    change p-a+a = 0+a at he
    rw [Int.sub_eq_add_neg, addAssoc, addComm (-a), cancel, Int.add_zero, zeroAdd] at he
    exact he
  have ha := eq ▸ productPos h
  refine ⟨semidefinite h (by rw [g]; exact (nonnegIff _).mpr ⟨0,rfl⟩),
    p*a,a,witness h,positiveNe (posMul (productPos h) ha),?_⟩
  rw [witnessValue, g, Int.mul_zero]

theorem collapse {rows p a} (h : Medium rows p a) (g : 0 < -(p-a)) :
    SingleUnstable rows := by
  have ha : 0 < a := by
    have eq : p + -(p-a) = a := by
      rw [Int.sub_eq_add_neg, negateSum, Int.neg_neg, ← addAssoc, cancel, zeroAdd]
    exact eq ▸ posAdd (weak (productPos h)) g
  refine ⟨atMostOne h,p*a,a,witness h,positiveNe (posMul (productPos h) ha),?_⟩
  apply (negative _).mpr
  rw [witnessValue, ← mulNeg]
  exact posMul ha g

theorem excludesNull {rows} (h : Positive rows) (g : Marginal rows) : False := by
  obtain ⟨_,t,s,v,ne,e⟩ := g
  exact positiveNe (h v ne) e

theorem excludesNegative {rows} (h : Nonnegative rows) (g : SingleUnstable rows) :
    False := by
  obtain ⟨_,t,s,v,_,e⟩ := g
  exact incompatible (h v) ((negative _).mp e)

theorem stableExclusive {rows} (h : Positive rows) (g : SingleUnstable rows) :
    False := by
  obtain ⟨_,t,s,v,ne,e⟩ := g
  exact incompatible (weak (h v ne)) ((negative _).mp e)

theorem positiveIff {rows p a} (h : Medium rows p a) : Positive rows ↔ 0 < p-a := by
  refine ⟨?_,stable h⟩
  intro hp
  rcases splitSign (p-a) with g | g | g
  · exact g
  · exact False.elim (excludesNull hp (critical h g))
  · exact False.elim (stableExclusive hp (collapse h g))

theorem marginalIff {rows p a} (h : Medium rows p a) : Marginal rows ↔ p-a = 0 := by
  refine ⟨?_,critical h⟩
  intro hc
  rcases splitSign (p-a) with g | g | g
  · exact False.elim (excludesNull (stable h g) hc)
  · exact g
  · exact False.elim (excludesNegative hc.left (collapse h g))

theorem unstableIff {rows p a} (h : Medium rows p a) :
    SingleUnstable rows ↔ p-a < 0 := by
  refine ⟨?_,fun e => collapse h ((negative _).mp e)⟩
  intro hu
  rcases splitSign (p-a) with g | g | g
  · exact False.elim (stableExclusive (stable h g) hu)
  · exact False.elim (excludesNegative (critical h g).left hu)
  · exact (negative _).mpr g

/- Write k for k² and x,y,z,w for squared sound speeds. -/
theorem thresholdTwo (k x y a b : Int) :
    det2 (k*x-a) (-b) (-a) (k*y-b) = k*(k*x*y-(a*y+b*x)) := by
  rw [jeansTwo]
  simp only [Int.sub_eq_add_neg, dist, distR, negMul, mulNeg, negateSum, Int.neg_neg, -eq_self]
  apply balance
  all_goals repeat first | apply plus | apply minus | apply atom
  simp only [Int.add_zero, zeroAdd, oneMul, mulOne, mulAssoc, mulComm, mulSwap,
    addAssoc, addComm, addSwap, -eq_self] <;> rfl

theorem thresholdThree (k x y z a b c : Int) :
    det3 (k*x-a) (-b) (-c) (-a) (k*y-b) (-c) (-a) (-b) (k*z-c) =
    k*k*(k*x*y*z-(a*y*z+b*x*z+c*x*y)) := by
  rw [jeansThree]
  simp only [Int.sub_eq_add_neg, dist, distR, negMul, mulNeg, negateSum, Int.neg_neg, -eq_self]
  apply balance
  all_goals repeat first | apply plus | apply minus | apply atom
  simp only [Int.add_zero, zeroAdd, oneMul, mulOne, mulAssoc, mulComm, mulSwap,
    addAssoc, addComm, addSwap, -eq_self] <;> rfl

theorem thresholdFour (k x y z w a b c d : Int) :
    det4 (k*x-a) (-b) (-c) (-d) (-a) (k*y-b) (-c) (-d)
         (-a) (-b) (k*z-c) (-d) (-a) (-b) (-c) (k*w-d) =
    k*k*k*(k*x*y*z*w-(a*y*z*w+b*x*z*w+c*x*y*w+d*x*y*z)) := by
  rw [jeansFour]
  simp only [Int.sub_eq_add_neg, dist, distR, negMul, mulNeg, negateSum, Int.neg_neg, -eq_self]
  apply balance
  all_goals repeat first | apply plus | apply minus | apply atom
  simp only [Int.add_zero, zeroAdd, oneMul, mulOne, mulAssoc, mulComm, mulSwap,
    addAssoc, addComm, addSwap, -eq_self] <;> rfl

/- Matrix numerators. The common denominator is n. -/
structure Mat where
  a : Int
  b : Int
  c : Int
  d : Int

def area (m : Mat) := det2 m.a m.b m.c m.d
def pullback (m : Mat) : Mat :=
  ⟨m.a*m.c-m.c*m.a, m.a*m.d-m.c*m.b, m.b*m.c-m.d*m.a, m.b*m.d-m.d*m.b⟩
def canonical (n : Int) : Mat := ⟨0,n*n,-(n*n),0⟩

theorem alternating (m : Mat) :
    pullback m = ⟨0,area m,-area m,0⟩ := by
  unfold pullback area det2
  congr 1 <;> simp only [Int.sub_eq_add_neg, negateSum, Int.neg_neg, mulComm, addComm, -eq_self] <;>
    first | rfl | exact cancel _

theorem symplectic {m : Mat} {n : Int} (h : area m = n*n) :
    pullback m = canonical n := by
  rw [alternating, h]
  rfl

def verlet (h w : Int) : Mat :=
  ⟨4-2*h*h*w,4*h,-(h*w*(4-h*h*w)),4-2*h*h*w⟩

def cayley (h w : Int) : Mat :=
  ⟨4-h*h*w,4*h,-(4*h*w),4-h*h*w⟩

def euler (h w : Int) : Mat := ⟨1,h,-(h*w),1⟩

theorem kickIdentity (c x : Int) :
    (c-2*x)*(c-2*x)+4*x*(c-x) = c*c := by
      simp only [show (4:Int) = 2+2 from rfl, show (2:Int) = 1+1 from rfl,
        Int.sub_eq_add_neg, dist, distR, negMul, mulNeg, negateSum, Int.neg_neg, -eq_self]
      apply balance
      all_goals repeat first | apply plus | apply minus | apply atom
      simp only [Int.add_zero, zeroAdd, oneMul, mulOne, mulAssoc, mulComm, mulSwap,
        addAssoc, addComm, addSwap, -eq_self] <;> rfl

theorem verletArea (h w : Int) : area (verlet h w) = 4*4 := by
  change (4-2*h*h*w)*(4-2*h*h*w)-4*h*(-(h*w*(4-h*h*w))) = _
  rw [mulNeg, Int.sub_eq_add_neg (a := (4-2*h*h*w)*(4-2*h*h*w)), Int.neg_neg,
      show 2*h*h*w = 2*(h*h*w) by simp only [mulAssoc, -eq_self] <;> rfl,
      show 4*h*(h*w*(4-h*h*w)) = 4*(h*h*w)*(4-h*h*w) by
        simp only [mulAssoc, -eq_self] <;> rfl]
  exact kickIdentity _ _

theorem sumSquare (c x : Int) :
    (c-x)*(c-x)+4*c*x = (c+x)*(c+x) := by
      simp only [show (4:Int) = 2+2 from rfl, show (2:Int) = 1+1 from rfl,
        Int.sub_eq_add_neg, dist, distR, negMul, mulNeg, negateSum, Int.neg_neg, -eq_self]
      apply balance
      all_goals repeat first | apply plus | apply minus | apply atom
      simp only [Int.add_zero, zeroAdd, oneMul, mulOne, mulAssoc, mulComm, mulSwap,
        addAssoc, addComm, addSwap, -eq_self] <;> rfl

theorem cayleyArea (h w : Int) : area (cayley h w) = (4+h*h*w)*(4+h*h*w) := by
  rw [← sumSquare]
  change (4-h*h*w)*(4-h*h*w)-4*h*(-(4*h*w)) = _
  rw [show 4*h*(-(4*h*w)) = -(4*4*(h*h*w)) by
        rw [mulNeg]
        simp only [mulAssoc, mulComm, mulSwap, -eq_self] <;> rfl,
      Int.sub_eq_add_neg, Int.neg_neg]

theorem cayleyDenominator (h : Int) {w : Int} (hw : 0 ≤ w) : 0 < 4+h*h*w := by
  rw [addComm]
  exact posAdd (nnMul (sqNonneg h) hw) ((posIff _).mpr ⟨3,rfl⟩)

theorem verletPreserves (h w : Int) : pullback (verlet h w) = canonical 4 :=
  symplectic (verletArea h w)

theorem cayleyPreserves (h w : Int) :
    pullback (cayley h w) = canonical (4+h*h*w) :=
  symplectic (cayleyArea h w)

def energy (k n x y : Int) := k*x*x+n*y*y

def after (m : Mat) (k n x y : Int) :=
  energy k n (m.a*x+m.b*y) (m.c*x+m.d*y)

theorem invariant (a b k n x y : Int) :
    after ⟨a,n*b,-(b*k),a⟩ k n x y =
    area ⟨a,n*b,-(b*k),a⟩ * energy k n x y := by
  unfold after energy area det2
  simp only [Int.sub_eq_add_neg, dist, distR, negMul, mulNeg, negateSum, Int.neg_neg, -eq_self]
  apply balance
  all_goals repeat first | apply plus | apply minus | apply atom
  simp only [Int.add_zero, zeroAdd, oneMul, mulOne, mulAssoc, mulComm, mulSwap,
    addAssoc, addComm, addSwap, -eq_self] <;> rfl

theorem verletShadow (h w x y : Int) :
    after (verlet h w) (w*(4-h*h*w)) 4 x y = 4*4 * energy (w*(4-h*h*w)) 4 x y := by
  rw [← verletArea h w]
  unfold verlet
  rw [mulAssoc h w]
  exact invariant _ _ _ _ _ _

theorem cayleyEnergy (h w x y : Int) :
    after (cayley h w) w 1 x y = (4+h*h*w)*(4+h*h*w) * energy w 1 x y := by
  rw [← cayleyArea h w]
  have hInv := invariant (4-h*h*w) (4*h) w 1 x y
  rw [oneMul] at hInv
  exact hInv

theorem eulerArea (h w : Int) : area (euler h w) = 1+h*h*w := by
  unfold area det2 euler
  change 1*1-h*(-(h*w)) = _
  rw [mulNeg, Int.sub_eq_add_neg, Int.neg_neg, ← mulAssoc]
  rfl

theorem eulerExpands {h w : Int} (hh : h ≠ 0) (hw : 0 < w) :
    1 < area (euler h w) := by
  apply (difference _ _).mpr
  rw [eulerArea, addComm 1, Int.sub_eq_add_neg, addAssoc, cancel, Int.add_zero]
  exact posMul (sqPos hh) hw

theorem oscillatoryExpansion {h ω : Int} (hh : h ≠ 0) (hw : ω ≠ 0) :
    1 < area (euler h (ω*ω)) := eulerExpands hh (sqPos hw)

/- Centered second difference of a coordinate square, with forward and
   backward increments f and b. Multiply by mass and sum over coordinates. -/
theorem centeredMoment (x f b : Int) :
    (x+f)*(x+f) - 2*x*x + (x-b)*(x-b) =
      f*f + b*b + 2*x*(f-b) := by
  simp only [show (2:Int) = 1+1 from rfl, Int.sub_eq_add_neg, dist, distR,
    negMul, mulNeg, negateSum, Int.neg_neg, -eq_self]
  apply balance
  all_goals repeat first | apply plus | apply minus | apply atom
  simp only [Int.add_zero, zeroAdd, oneMul, mulOne, mulAssoc, mulComm, mulSwap,
    addAssoc, addComm, addSwap, -eq_self] <;> rfl

/- For a homogeneous potential of degree -1 the force virial is U. -/
def acceleration (t u : Int) := 2*(2*t+u)

theorem lagrangeJacobi (t u : Int) : acceleration t u = 2*(t+(t+u)) := by
  unfold acceleration
  rw [show (2:Int) = 1+1 from rfl, distR 1 1 t, oneMul, addAssoc]

theorem fromForce {t u f i : Int} (force : f = u) (moment : i = 4*t+2*f) :
    i = acceleration t u := by
  rw [moment, force]
  unfold acceleration
  rw [dist, ← mulAssoc]
  rfl

theorem discreteVirial {x f b t u : Int} (kinetic : f*f+b*b = 4*t)
    (force : x*(f-b) = u) :
    (x+f)*(x+f)-2*x*x+(x-b)*(x-b) = acceleration t u := by
  rw [centeredMoment, kinetic, mulAssoc 2 x, force]
  exact fromForce rfl rfl

theorem zeroEnergy {t u : Int} (e : t+u = 0) : acceleration t u = 2*t := by
  rw [lagrangeJacobi, e, Int.add_zero]

theorem strictVirial {t u : Int} (e : t+u = 0) (ht : 0 < t) :
    0 < acceleration t u := by
  rw [zeroEnergy e]
  exact posMul ((posIff _).mpr ⟨1,rfl⟩) ht

theorem factorTwo (x : Int) : 2*x = 0 ↔ x = 0 := by
  constructor
  · intro h
    rcases splitSign x with a | a | a
    · exact False.elim (positiveNe (posMul ((posIff _).mpr ⟨1,rfl⟩) a) h)
    · exact a
    · have e : 2*(-x) ≠ 0 := positiveNe (posMul ((posIff _).mpr ⟨1,rfl⟩) a)
      rw [mulNeg, h, Int.neg_zero] at e
      exact False.elim (e rfl)
  · intro h
    rw [h, Int.mul_zero]

theorem stationary (t u : Int) : acceleration t u = 0 ↔ 2*t+u = 0 :=
  factorTwo _

theorem equilibrium (t u : Int) : 2*t+u = 0 ↔ t+u = -t := by
  constructor
  · intro h
    rw [show (2:Int) = 1+1 from rfl, distR, oneMul, addAssoc] at h
    rw [← zeroAdd (t+u), ← cancel t, addComm t (-t), addAssoc, h, Int.add_zero]
  · intro h
    rw [show (2:Int) = 1+1 from rfl, distR, oneMul, addAssoc, h, cancel]

theorem stationaryEnergy (t u : Int) : acceleration t u = 0 ↔ t+u = -t :=
  Iff.trans (stationary t u) (equilibrium t u)

#print axioms natAssoc
#print axioms natDist
#print axioms diffZero
#print axioms zeroDiff
#print axioms diffStep
#print axioms shift
#print axioms repr
#print axioms addComm
#print axioms zeroAdd
#print axioms diffNeg
#print axioms diffPlus
#print axioms addAssoc
#print axioms addSwap
#print axioms cancel
#print axioms mulComm
#print axioms negMul
#print axioms mulNeg
#print axioms mulNat
#print axioms mulDiff
#print axioms mulAssoc
#print axioms mulSwap
#print axioms dist
#print axioms distR
#print axioms mulOne
#print axioms oneMul
#print axioms zeroMul
#print axioms addCancel
#print axioms atom
#print axioms minus
#print axioms plus
#print axioms negateSum
#print axioms balance
#print axioms border
#print axioms posIff
#print axioms nonnegIff
#print axioms positiveNe
#print axioms weak
#print axioms splitSign
#print axioms incompatible
#print axioms positiveOfNe
#print axioms nnAdd
#print axioms posAdd
#print axioms nnMul
#print axioms posMul
#print axioms sqNonneg
#print axioms sqPos
#print axioms unscale
#print axioms unscaleStrict
#print axioms difference
#print axioms negative
#print axioms symmetricTwo
#print axioms symmetricThree
#print axioms symmetricFour
#print axioms jeansTwo
#print axioms perturbedPair
#print axioms jeansThree
#print axioms cofactorB
#print axioms cofactorC
#print axioms cofactorD
#print axioms jeansFour
#print axioms thresholdStep
#print axioms thresholdRises
#print axioms marginFalls
#print axioms coordinate
#print axioms productPos
#print axioms sumNonneg
#print axioms diagonalNonneg
#print axioms activeCoordinate
#print axioms retainPositive
#print axioms transverse
#print axioms zeroCases
#print axioms kernelPair
#print axioms atMostOne
#print axioms squareResidual
#print axioms component
#print axioms schurStep
#print axioms residual
#print axioms schurBorder
#print axioms schurForm
#print axioms scaleDirection
#print axioms witness
#print axioms witnessValue
#print axioms stable
#print axioms semidefinite
#print axioms critical
#print axioms collapse
#print axioms excludesNull
#print axioms excludesNegative
#print axioms stableExclusive
#print axioms positiveIff
#print axioms marginalIff
#print axioms unstableIff
#print axioms thresholdTwo
#print axioms thresholdThree
#print axioms thresholdFour
#print axioms alternating
#print axioms symplectic
#print axioms kickIdentity
#print axioms verletArea
#print axioms sumSquare
#print axioms cayleyArea
#print axioms cayleyDenominator
#print axioms verletPreserves
#print axioms cayleyPreserves
#print axioms invariant
#print axioms verletShadow
#print axioms cayleyEnergy
#print axioms eulerArea
#print axioms eulerExpands
#print axioms oscillatoryExpansion
#print axioms centeredMoment
#print axioms lagrangeJacobi
#print axioms fromForce
#print axioms discreteVirial
#print axioms zeroEnergy
#print axioms strictVirial
#print axioms factorTwo
#print axioms stationary
#print axioms equilibrium
#print axioms stationaryEnergy

end Exact
