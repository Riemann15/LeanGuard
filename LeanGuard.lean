import Std

namespace LeanGuard

/-- Only synthetic operations in a single-draft sandbox.
    Granting review is not an agent operation. -/
inductive Action where
  | inspect | edit | publish | restricted | unknown
  deriving DecidableEq, Repr

structure State where
  reviewed : Bool
  everPublished : Bool
  deriving DecidableEq, Repr

def initial : State := ⟨false, false⟩

/-- Trusted, external review of the current draft. -/
def grantReview (s : State) : State :=
  { s with reviewed := true }

/-- The only policy decision function in the abstract machine. -/
def allowed (s : State) : Action → Bool
  | .inspect => true
  | .edit => true
  | .publish => s.reviewed
  | .restricted => false
  | .unknown => false

/-- Denied requests leave the modeled state unchanged.
    Editing invalidates review; publication consumes it. -/
def step (s : State) (a : Action) : State :=
  if allowed s a then
    match a with
    | .edit => { s with reviewed := false }
    | .publish => ⟨false, true⟩
    | _ => s
  else s

def run (s : State) : List Action → State
  | [] => s
  | a :: rest => run (step s a) rest

theorem restricted_denied (s : State) :
    allowed s .restricted = false := rfl

theorem unknown_denied (s : State) :
    allowed s .unknown = false := rfl

theorem publish_requires_review (s : State) :
    allowed s .publish = true → s.reviewed = true := by
  intro h
  exact h

theorem denied_no_change (s : State) (a : Action)
    (h : allowed s a = false) : step s a = s := by
  simp [step, h]

theorem edit_invalidates_review (s : State) :
    (step s .edit).reviewed = false := by
  simp [step, allowed]

theorem publish_consumes_review (s : State) (h : s.reviewed = true) :
    (step s .publish).reviewed = false := by
  simp [step, allowed, h]

theorem publish_sets_flag (s : State) (h : s.reviewed = true) :
    (step s .publish).everPublished = true := by
  simp [step, allowed, h]

theorem immediate_repeat_denied (s : State) (h : s.reviewed = true) :
    allowed (step s .publish) .publish = false := by
  exact publish_consumes_review s h

theorem agent_cannot_create_review (s : State) (a : Action)
    (h : s.reviewed = false) : (step s a).reviewed = false := by
  cases a <;> simp [step, allowed, h]

theorem no_unreviewed_publish_step (s : State) (a : Action)
    (hr : s.reviewed = false) (hp : s.everPublished = false) :
    (step s a).everPublished = false := by
  cases a <;> simp [step, allowed, hr, hp]

/-- For arbitrary finite agent-only traces (no external grantReview),
    initial lack of review and publication imply no publication. -/
theorem no_unreviewed_publish_trace (s : State) (actions : List Action)
    (hr : s.reviewed = false) (hp : s.everPublished = false) :
    (run s actions).everPublished = false := by
  induction actions generalizing s with
  | nil => exact hp
  | cons a rest ih =>
      apply ih
      · exact agent_cannot_create_review s a hr
      · exact no_unreviewed_publish_step s a hr hp

theorem initial_trace_safe (actions : List Action) :
    (run initial actions).everPublished = false := by
  exact no_unreviewed_publish_trace initial actions rfl rfl

#eval allowed initial .publish
#eval allowed (grantReview initial) .publish
#eval run (grantReview initial) [.edit, .publish]
#eval run (grantReview initial) [.publish, .publish]
#print axioms initial_trace_safe

end LeanGuard
