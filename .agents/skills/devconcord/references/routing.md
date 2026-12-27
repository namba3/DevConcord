# Command and Intent Routing

These are logical instructions interpreted by the agent using this Skill. They are not shell commands, guaranteed native slash commands, or proof that a host discovered or executed a workflow.

## Command map

| Logical command | Primary internal module | Typical result and authority |
|---|---|---|
| `design explore` | `design/devconcord-design-orchestration` | Read-only exploration and bounded options |
| `design create` | `design/devconcord-design-orchestration` plus relevant design specialist | User-authorized design artifacts |
| `design evolve` | `design/devconcord-design-orchestration` | Improve delegated design assets and preserve approved contracts |
| `develop plan` | `development/devconcord-development-orchestration` | Read-only next-work/iteration plan, quality gates, budget, and continue/stop criteria |
| `develop implementation-plan` | `development/devconcord-implementation-planning` | Read-only decomposition of a specified change into ordered, verifiable increments |
| `develop issue` | `development/devconcord-issue-driven-development` | Select and implement bounded existing issue work when authorized |
| `develop batch` | `development/devconcord-issue-driven-development` | Bounded issue batch with dependency and evidence controls |
| `develop iterate` | `development/devconcord-development-orchestration` | Finite implementation, verification, review, and continue/stop cycle |
| `develop stabilize` | `development/devconcord-development-orchestration` | Authorized stabilization without feature expansion |
| `develop unblock` | `development/devconcord-decision-resolution` | Bounded blocker discovery, decision support, safe resolution/bypass, or escalation |
| `decide scan` | `development/devconcord-decision-resolution` | Read-only classification of blockers/open decisions and canonical record checks |
| `decide investigate` | `development/devconcord-decision-resolution` | Decision-changing evidence gathering; experiments need separate authorization |
| `decide compare` | `development/devconcord-decision-resolution` | Evidence-based alternative comparison and counterarguments |
| `decide recommend` | `development/devconcord-decision-resolution` | Decision Packet or concise recommendation; not approval |
| `decide resolve` | `development/devconcord-decision-resolution` | Authorized canonical decision update; does not authorize implementation |
| `evolution scan` | `development/devconcord-evolution-intake` | Read-only proposal and link audit |
| `evolution evaluate` | `development/devconcord-evolution-intake` | Read-only evidence, options, and bounded evaluation |
| `evolution recommend` | `development/devconcord-evolution-intake` | Read-only intake, hold, or rejection recommendation |
| `evolution resolve` | `development/devconcord-evolution-intake` | Authorized human-directed intake, hold, or rejection; no implementation |
| `evolution auto-intake` | `development/devconcord-evolution-intake` | Explicit bounded delegated intake or hold; never rejects or implements |
| `review repository` | `verification/devconcord-repository-review` | Evidence-based read-only findings |
| `review impact` | `verification/devconcord-repository-review` | Proposed-change impact assessment |
| `review product` | `verification/devconcord-product-review` | Connected product journeys, processing/interaction flow, and screen/component choices; read-only findings |
| `review gap` | `verification/devconcord-gap-analysis` | Read-only cross-cutting assessment and priorities |
| `verify test-design` | `verification/devconcord-test-design` | Independent verification strategy and cases |
| `diagnose root-cause` | `verification/devconcord-root-cause-analysis` | Falsifiable hypotheses, evidence, and safe experiments |
| `quality performance` | `quality/devconcord-design-performance` | Workload-grounded performance requirements/design |
| `quality robustness` | `quality/devconcord-design-robustness` | Failure contracts, invariants, and recovery design |
| `quality security` | `quality/devconcord-design-security` | Risk-scoped assets, threats, controls, and verification |
| `quality replaceability` | `quality/devconcord-design-replaceability` | Value-based dependency boundary decisions |
| `quality observability` | `quality/devconcord-observability-design` | Diagnostic questions and proportionate safe signals |
| `quality ux` | `design/devconcord-ux-functional-design` | User tasks, behavior, state, and acceptance conditions |
| `quality documentation` | `quality/devconcord-documentation-architecture` | Reader-centered structure, source of truth, and navigation |
| `lifecycle compatibility` | `lifecycle/devconcord-compatibility-migration` | Actual public/persisted/exchanged contract change only |
| `lifecycle release` | `lifecycle/devconcord-release-engineering` | Explicit release candidate/distribution assessment; no automatic release |
| `lifecycle dependencies` | `lifecycle/devconcord-dependency-governance` | Dependency maintenance, update decisions or material advisory risks |
| `manage bootstrap` | `management/devconcord-bootstrap-from-design` | Design-grounded repository foundation within requested scope |
| `manage adopt` | `management/devconcord-adopt-guidance` | Selective guidance adoption preserving local rules |
| `manage sync` | `management/devconcord-sync-guidance` | Safe synchronization with per-document baselines |
| `manage guidance` | `management/devconcord-generate-agent-guidance` | Requested AGENTS.md, REVIEW.md, or both |
| `manage issue` | `management/devconcord-issue-management` | Issue-management entrypoint; inspect read-only when no operation is specified |
| `manage issue inspect/archive/restore` | `management/devconcord-issue-management` | Read-only issue audit, bounded terminal-record archiving or authorized restore |
| `manage reference` | `management/devconcord-reference` | Version-pinned local source material |
| `evaluate agent` | `evaluation/devconcord-agent-behavior-evaluation` | Scenario-based evaluation with independent evidence |

## Natural-language routing

Route by desired outcome, target, expected artifact, and authority, not by a keyword alone:

- “Continue with the next important issue in the existing tracker” → `develop issue`; inspect the tracker and select a bounded issue instead of asking the user to name an internal module.
- “Keep working through the next few issues, verifying each step” → `develop iterate` when the user delegates a finite development loop; use `develop issue` for a single issue or explicitly bounded batch.
- “Review the whole product by walking through its workflows and screens” → `review product` (read-only; GUI criteria only when applicable).
- “Review this repository” → `review repository`.
- “How should we proceed with development from here?” → `develop plan` (read-only iteration plan and stop conditions).
- “How should this feature be divided into implementation steps?” → `develop implementation-plan`.
- “Assess this feature idea” → `design explore` for read-only, bounded exploration; report the candidate and its record destination per issue-tracking §§4.14–4.15. Do not create a record or start implementation without the corresponding authority.
- “Which recorded evolution proposals should we take into the backlog?” → `evolution recommend`; keep records unchanged.
- “Apply my intake/hold/rejection decision for EVOL-####” → `evolution resolve`; do not start the work.
- “Automatically take eligible EVOL proposals into the issue register; hold the rest” → `evolution auto-intake` only with explicit bounded delegation; never reject automatically.
- “Improve this approved/delegated design” → `design evolve`; “implement authorized feature work in ISS-####, linked from accepted proposal ISS-####” → `develop issue` for the implementation ISS. Keep proposal/evaluation and implementation issues distinct when both exist. Adoption alone is not implementation authority.
- “Implement the next important issues and verify them iteratively” → `develop issue` for issue selection, or `develop iterate` when the user delegates the broader loop.
- “Resolve what is preventing this work” → inspect the current issue and evidence; use `develop unblock` only for a material verified blocker, otherwise proceed with safe independent work.
- “Investigate this open decision and recommend a choice” → `decide investigate` and `decide recommend` when the decision is material; inspect existing records first and do not treat a recommendation as approval.
- “Improve the existing design” → `design evolve`.
- “Resume the interrupted work” → inspect current repository state and the existing HANDOFF if present, revalidate its evidence, then select the applicable development workflow. Do not create a HANDOFF for a routine task.
- “Find why this test/regression fails” → `diagnose root-cause`; diagnosis alone does not authorize the fix.
- “Stabilize quality without adding features” → `develop stabilize`.
- “Find and remove the blockers preventing these issues from progressing” → `develop unblock`; resolve only within current authority, otherwise identify safe independent work or escalate.
- “Find unresolved decisions” → `decide scan` (read-only).
- “Investigate/compare/recommend/resolve this decision” → the matching `decide` workflow; investigation defaults to read-only, recommendations are not approvals, and `resolve` requires current authority.
- “Resume this long-running task from its handoff” → the applicable `develop issue` or `develop iterate` workflow; inspect and revalidate the existing handoff before continuing. Do not create a handoff for routine work or treat it as authority.
- “Inspect issue records / archive finished issues / restore an archived issue” → `manage issue inspect/archive/restore`. Archive and restore require change authorization; inspect remains read-only.
- “Synchronize adopted DevConcord guidance” → `manage sync`.
- “Migrate safely from an old persisted format” → `lifecycle compatibility`.
- A dependency update, periodic dependency maintenance, advisory/security update, or licensing/supply-chain assessment → `lifecycle dependencies`. A material advisory does not wait for routine updates.
- A request to prepare a release candidate or validate installation/update/rollback → `lifecycle release`.

## Normalize and resolve ambiguity

Accept case differences, whitespace variations, and a short form only when it maps to exactly one command. Reject unknown command areas/intents with the nearest valid commands. If required context is missing, first inspect repository evidence and available guidance. A choice between equally safe procedures is an internal routing decision: select the smallest procedure that meets the stated goal. Ask only when repository evidence cannot resolve an ambiguity that changes user intent, scope, authority, important deliverables, or risk acceptance. A natural-language request never grants broader edit, external-operation, approval, or Git authority. For read-only requests, keep work read-only. For multiple outcomes, name the primary workflow and the small set of relevant supporting modules; never imply automatic cross-Skill invocation.

Resolve `develop plan` versus `develop implementation-plan` by the requested outcome: planning the development loop and its continue/stop decision selects Development Orchestration; splitting a specified change into implementation increments selects Implementation Planning. Do not infer implementation permission from either plan.
