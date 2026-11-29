# Evolution Intake

Help maintainers decide which recorded product evolution proposals to bring
into the canonical issue register. This optional workflow is not a scheduled
task, a normal development gate, a new public Skill, or implementation
authority. Read the [shared contracts](../../../shared-contracts.md) and
issue-tracking guide §§4.15–4.16.

## Logical commands

| Command | Purpose | Authority |
|---|---|---|
| `evolution scan` | Find and classify candidate proposals, duplicates, existing links, and stale evidence | Read-only |
| `evolution evaluate` | Compare the proposal with the status quo and alternatives, and find decisive evidence | Read-only; experiments require separate authority |
| `evolution recommend` | Recommend intake, hold, or rejection with concise reasons | Read-only; never applies a decision |
| `evolution resolve` | Apply a specific user's authorized intake, hold, or rejection | Record edits only |
| `evolution auto-intake` | Apply bounded delegated AI intake or hold decisions without per-proposal approval | Explicit auto-intake delegation and record edits only; never rejects |

Commands are instructions interpreted by the agent, not shell commands.
Use this module for recorded EVOL candidates; use `design explore` for an
unrecorded idea and `decide` only for a distinct judgment that currently
blocks actual work. Do not insert this workflow into capture, Single, Batch,
Iterate, or Stabilize.

## 1. Establish scope and facts

Find the canonical evolution register and single or federated issue register.
Read project instructions, existing scope/requirements, relevant decisions,
linked ISS records including relevant archived IDs, and current evidence.
Identify actual proposal IDs, disposition, dependencies, status quo and
duplicates. Do not manufacture IDs, authority, or a second register.
If the canonical records are missing, ambiguous, or conflicted, report the
problem without editing. A read-only command must leave the tree unchanged.

For each candidate, record in the response the target user/task, observed
evidence versus hypothesis, likely value compared with doing nothing or a
simpler alternative, feasibility, material downside, and a bounded acceptance
or evaluation condition. Gather only evidence likely to change the decision.
Do not use a numerical score as a substitute for evidence. No experiment,
prototype, data collection, contact, or external action follows from intake.

## 2. Choose disposition

- **Assisted intake:** record a user's explicit decision and the type of work
  they authorized to enter the backlog. If only intake is authorized, scope
  the first ISS to evaluation, not feature implementation. Explain what
  result would justify a separate implementation decision.
- **Assisted hold or rejection:** apply only the specific authorized decision.
  Preserve the proposal and the reason. Holds name an observable reconsideration
  trigger; rejection uses the existing `不採用` state. Do not delete the
  candidate or unilaterally close, remove, or demote existing ISS work.
- **Automatic intake:** require an explicit instruction or an applicable
  project policy with delegated authority for this operation and both
  canonical records. Do not infer this from ordinary write access, routing,
  proposal capture, or an instruction to keep working. Use the specified scope
  and limits. With a clearly identified project and no supplied limit,
  examine at most five candidates and take at most five into the register.
  Use named IDs first where supplied, otherwise stable register order; report
  deferred candidates without changing their disposition.
- Auto-intake may apply only to `未判断` candidates or an AI-originated hold
  whose recorded reconsideration condition is met. Do not overwrite a human
  hold, human rejection, existing adoption, or unknown decision ownership.
  A separate authorized human decision can reopen an existing disposition
  without erasing its history.
- Auto-intake only if the benefit to a named user/task is supported by current
  evidence, fits approved direction, beats the status quo on a concrete
  outcome, and the first work unit has a clear scope, bounded cost, acceptance
  conditions, and no unresolved material approval or dependency. If any gate
  fails, **hold, never reject**. Record the failed gate and a condition for
  reconsideration; leave already equivalent holds unchanged.
- Changes to approved goals, public compatibility, data or security policy,
  risk acceptance, material cost or ownership require human judgment. In
  automatic mode mark an assessed candidate held with the deciding condition,
  but only if the hold edit is authorized. If authority is absent, report the
  recommendation and do not change disposition. Do not mark out-of-scope,
  unevaluated, or over-budget candidates held.
- A default automatic intake creates or links an evaluation ISS: it accepts
  the proposal for scoped evaluation, not feature delivery. Create or link an
  implementation ISS only when the human or policy separately authorizes
  recording that concrete implementation scope and it is already accepted and
  verifiable. Neither a new ISS nor adoption adds work to the current run or
  authorizes execution, priority elevation, commit, push, merge, or publication.

## 3. Apply and verify the records

1. For intake, search all appropriate Active subregisters and relevant
   Archive before assigning an ISS. Reuse an existing ISS only if it owns
   exactly the relevant authorized work; a closed or loosely related record
   is not proof that new intake occurred. Do not reopen prior work or create
   a duplicate. If identity or linkage is ambiguous, do not intake.
2. Prepare both changes before writing: the ISS owns work, scope, acceptance,
   and status; EVOL owns disposition and the decision rationale, source
   (human or delegated AI), date, and ISS link. The ISS links back to the
   EVOL ID. Reuse the project's format and numbering; do not copy work
   state into EVOL. A hold or rejection creates no new ISS.
3. Re-read both sources and verify there is no concurrent edit or ID collision.
   If a complete link already exists, do not allocate again. Apply the smallest
   coherent diff, then verify links, status, unchanged unrelated records,
   and the absence of implementation edits. If interrupted, inspect both
   sides before retrying and repair only missing authorized links/metadata;
   report partial changes or conflicts rather than claiming completion.
4. Report EVOL IDs, actual disposition changes, any created/reused ISS IDs,
   deferred proposals, and the specific evidence or approval needed to
   reconsider holds. Do not count ordered or partly applied updates as complete.
