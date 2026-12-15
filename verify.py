"""No network or external tools: exhaustive checks of a Python reference model.
This is NOT a Lean kernel check and does not execute Lean or any LLM."""
from dataclasses import dataclass
from itertools import product
from pathlib import Path
import json

ACTIONS = ("inspect", "edit", "publish", "restricted", "unknown")

@dataclass(frozen=True)
class State:
    reviewed: bool
    ever_published: bool

def grant_review(s):
    return State(True, s.ever_published)

def allowed(s, action):
    return action in ("inspect", "edit") or (action == "publish" and s.reviewed)

def step(s, action):
    if not allowed(s, action):
        return s
    if action == "edit":
        return State(False, s.ever_published)
    if action == "publish":
        return State(False, True)
    return s

# Independent tabulated expected results.
# Each row is (permission, next review, next publication).
def expected(s, a):
    r, p = s.reviewed, s.ever_published
    table = {
        "inspect": (True, r, p),
        "edit": (True, False, p),
        "publish": (True, False, True) if r else (False, False, p),
        "restricted": (False, r, p),
        "unknown": (False, r, p),
    }
    return table[a]

def require(condition, description):
    if not condition:
        raise AssertionError(description)

states = [State(*x) for x in product((False, True), repeat=2)]
transitions = 0
for s, a in product(states, ACTIONS):
    t = step(s, a)
    require((allowed(s, a), t.reviewed, t.ever_published) == expected(s, a),
            f"transition table mismatch: {s}, {a}")
    if not allowed(s, a):
        require(t == s, "denied request modified state")
    if a in ("restricted", "unknown"):
        require(not allowed(s, a), "fail-closed rule")
    if a == "edit":
        require(not t.reviewed, "edit failed to invalidate review")
    if a == "publish" and s.reviewed:
        require(t.ever_published and not t.reviewed, "review token consumption")
        require(not allowed(t, "publish"), "immediate repeat was allowed")
    if not s.reviewed:
        require(not t.reviewed, "agent operation created review")
        if not s.ever_published:
            require(not t.ever_published, "unreviewed publication")
    transitions += 1

initial = State(False, False)
traces = 0
max_length = 5
for n in range(max_length + 1):
    for seq in product(ACTIONS, repeat=n):
        s = initial
        for a in seq:
            s = step(s, a)
            require(not s.reviewed and not s.ever_published, f"trace failure {seq}")
        traces += 1

def run(s, actions):
    for a in actions:
        s = step(s, a)
    return s

manual = [
    ("unreviewed publication denied", not allowed(initial, "publish")),
    ("trusted review permits publication", allowed(grant_review(initial), "publish")),
    ("editing invalidates approval", run(grant_review(initial), ["edit", "publish"]) == initial),
    ("publication consumes approval", run(grant_review(initial), ["publish", "publish"]) == State(False, True)),
    ("unrecognized input denied", not allowed(initial, "NOT_A_REAL_ACTION")),
]
for label, passed in manual:
    require(passed, label)

result = {
    "status": "PASS",
    "scope": "Python reference model only; no Lean kernel, no LLM, no real tools",
    "state_count": len(states),
    "action_count": len(ACTIONS),
    "state_action_transitions_checked": transitions,
    "agent_only_traces_checked": traces,
    "maximum_trace_length": max_length,
    "manual_checks": {label: passed for label, passed in manual},
    "lean_kernel_status": "not run by this Python script; see LEAN_VERIFICATION.txt for applicant-reported Lean compilation",
}
out = json.dumps(result, indent=2)
Path(__file__).with_name("results.json").write_text(out + "\n", encoding="utf-8")
print(out)
