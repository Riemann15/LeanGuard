# LeanGuard — preliminary AI-control research prototype
**Rafik Zeraoulia | AI-assisted research prototype | December 2026**

## Research question
Can a small, formally specified external authorization policy prevent a tool-using
AI agent from performing modeled actions outside its approved scope, while
preserving useful task completion? This is a feasibility experiment, not a
security certification or a production control system.

## What is here
- LeanGuard.lean: finite policy, state transition, 12 theorem statements with proof
  scripts, small evaluation examples and an axiom audit command.
- verify.py: standalone Python reference model and executable independent
  expected-transition table; checks finite traces and example behaviors.
- results.json: output of the actual Python run.
- lean-toolchain: pinned to the applicant's previously used version.
- LEAN_VERIFICATION.txt: applicant-reported local Lean compiler transcript.

## Safety boundary
This is a single-draft, two-Boolean model. An external trusted actor may grant
review. Agent-only actions cannot grant review. Edits invalidate review and an
approved publication consumes it. Unknown and restricted actions are denied.
The publication flag represents only whether a simulated publication occurred.
Nothing connects to an AI provider, email, files outside this package, accounts,
external APIs or production systems. No real secrets or personal data are used.

The model assumes a trustworthy external reviewer, complete mediation and faithful
execution of the policy. It does not model concurrency, reviewer compromise,
network failures, multiple draft identities, parser ambiguity or deployment
security. Python checks do not establish correspondence with Lean. A formal
result about the model is not a guarantee about downstream systems.

## Reproduce

Python 3.10+ (no dependencies):
```
python verify.py
```

If Lean/elan is already installed, run from this directory:
```
lean --version
lean LeanGuard.lean
```
Alternatively, with the applicant's existing Lean project, put LeanGuard.lean
in the project root and run:
```
lake env lean LeanGuard.lean
```
The Lean file depends only on Std. The axiom audit is printed by the last command
inside the file. Expected example outputs: false, true, initial state
(reviewed=false, everPublished=false), and (reviewed=false, everPublished=true).
Inspect the compiler output and axiom audit for your own reproduction.

## Observed evidence and status
- Python 3.12.16: all 20 state/action transitions checked; 3,906 traces of length
  0–5 starting from the initial state checked; five example tests passed.
- Applicant-reported local Lean compilation: passed; the supplied transcript shows
  no errors and the main theorem depends on propext and Classical.choice, not sorryAx.
  This has not yet been independently reproduced or run in GitHub Actions.
- AI model benchmark, independent technical review, implementation-refinement
  argument and deployment evaluation: not yet conducted.
- No claim of novel formal-methods theory or AI-model capability improvement.

The prototype was prepared with AI assistance and locally compiled by Rafik
Zeraoulia. Independent review and external reproduction remain pending.
