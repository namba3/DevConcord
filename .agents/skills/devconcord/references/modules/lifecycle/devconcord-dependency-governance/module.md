# Dependency Governance

Make dependency decisions from project value, lifecycle, and evidence. An
available update is not automatically the best choice. This workflow implements
Dependency Maintenance (including its routine loop and Security Update Fast
Path); it is optional as a specialist invocation, not an excuse to ignore
material vulnerabilities. Request the canonical
`docs/common/dependency-maintenance.md` for adoption and operation details.

## Workflow

1. Identify the dependency, direct/transitive role, affected targets, current
   constraints and actual resolved version/source, actual use, owner, and the
   decision being requested. Include runtime, development, build/CI, native,
   toolchain, vendored and distribution dependencies when relevant.
   Apply Environment Reproducibility: keep recurring auxiliary tools in
   canonical dependency declarations, record platform/external prerequisites
   in canonical setup requirements, and synchronize affected declarations and
   instructions with the same change. Validate a clean environment when
   relevant without assuming an existing machine or installing without authority.
   Apply Isolated Experimentation when testing new dependencies or privileged
   operations; do not modify the host to obtain an experimental result. Use
   authorized isolated environments and keep verification scope explicit.
2. Gather current evidence proportionate to impact: maintenance and release
   health, supported platforms/runtimes, API stability, known vulnerabilities,
   license and obligations, provenance/supply-chain controls, performance,
   dependency graph complexity, and alternatives. Record source and date for
   volatile claims; do not infer security from version recency alone.
3. Establish or inspect the existing Dependency Maintenance Loop: identify
   detection sources, actual last successful scan, scope, owners and
   exceptional follow-up. Recommend weekly routine version checks and daily
   advisory checks plus event-driven alerts as adjustable defaults. On
   dependency and release changes refresh affected evidence. Do not install
   bots, enable repository settings, run scheduled jobs, disclose dependency
   data externally, or change permissions without appropriate authorization.
4. Compare keep, patch, update, replace, reduce use, remove, or accept risk.
   Include user value, migration cost, compatibility, test burden, operational
   and security impact, and reversibility. Do not recommend a change without
   checking the actual dependency contract and consumers. Prefer narrowly
   scoped changes with resolved versions and reproducible lockfiles.
5. For a security advisory, use the Security Update Fast Path below. Separate
   routine minor/patch updates from significant compatibility changes; do not
   assume SemVer or a green bot PR proves compatibility. For material changes
   connect version/API/data migration to `devconcord-compatibility-migration`
   and significant threats or boundaries to Security/Replaceability contracts.
   These are conditional specialists, not automatic dependencies.
6. Verify the actual final resolved versions and sources, lockfile diff,
   regression/build/test matrix, renewed vulnerability and license evidence,
   affected runtime/platform checks, performance and rollback or safe
   forward recovery as relevant. An audit failure, stale database, skipped
   dependency or unavailable environment is unknown, not clean. Separate
   proposed checks from checks actually run.
7. Record the decision and follow-up in existing ADR/issue/risk records. Do not
   create a parallel dependency inventory unless the project already uses one.
   Keep updates and remediation work separate from release/deployment
   authorization and evidence.

## Security Update Fast Path

- Confirm the authoritative advisory (CVE/GHSA/RUSTSEC or vendor), affected
  and fixed versions, publication/revision date, actual resolved dependency
  path, relevant features, platforms, exposure/privilege, exploitability and
  existing controls. Do not duplicate the same vulnerability under aliases.
  CVSS is not a substitute for assessing actual exposure or unknowns.
- Immediately triage critical, exploited or materially exposed risks rather
  than waiting for the routine update cadence; use existing priorities and
  a named owner, deadline and next check. The shared guide gives adjustable
  response targets, not guaranteed patch completion.
- Prefer the minimum suitable fixed release; if unavailable or incompatible,
  compare parent dependency changes, containment, replacement or removal,
  and time-limited authorized risk acceptance. Keep security remediation
  distinct from unrelated updates. Avoid force-upgrades, broad ignores,
  downgrades to a known vulnerable version and weakening tests. Obtain
  authorization for material product policy changes and any release action.
- Re-resolve and audit the final dependency graph, exercise affected paths
  and negative/regression tests, verify lockfile/release artifact identity.
  Distinguish a proposed or merged patch from a rebuilt and deployed fixed
  version. If the update fails checks, do not declare it secure; report the
  safest remaining mitigation and next decision.
- Open/update the existing issue and risk record when authorized, with
  advisory identity, affected version/scope, evidence, remediation/mitigation,
  owner/deadline and recheck. Exceptions require explicit acceptance,
  scope, expiry and mitigation; do not treat them as remediation.
  A bot may open reviewed PRs but may not auto-merge or publish without
  separately authorized policy and verified gates.

## Boundaries

- If dependencies are unchanged and no material dependency risk is in scope,
  do not require detailed dependency analysis for routine development.
  The session-level monitoring freshness check is proportionate; do not
  upgrade unrelated dependencies or enlarge a finite development budget.
- Security by Design owns assets, threats, and security invariants;
  Replaceability by Design owns dependency boundaries. This workflow compares
  dependency lifecycle choices without copying those detailed workflows.
- Use current authoritative sources for vulnerability, license, release, and
  support status. Unverified or inaccessible sources remain unknown.
- A serious discovered risk requires a proportionate response even if this
  Skill is unavailable or not used. Optionality does not excuse ignoring it.

## Deliverable

State the decision and dependency scope, resolved versions, evidence
sources/date, options and tradeoffs, compatibility/security/performance
consequences, chosen verification and results, monitoring coverage/freshness,
unresolved uncertainty, deadline/mitigation and existing record references.
Distinguish PR, merge, artifact, and deployment status.

## DevConcord References

Use `devconcord manage reference` when available for
`docs/common/dependency-maintenance.md`, security, replaceability,
`docs/common/environment-reproducibility.md` when environment requirements change,
`docs/common/isolated-experimentation.md` for isolated experiments,
requirements, ADR, and issue/risk guidance. If the Reference workflow cannot
be selected, use the configured source checkout directly, one needed path at a
time:

```sh
python3 /absolute/path/to/DevConcord/scripts/manage_skills.py reference \
  --skill devconcord \
  --path docs/common/dependency-maintenance.md \
  --revision installed
```

For Project Scope, also pass `--scope project --target <target-repository>`.
Do not silently switch revisions or claim unread references were used. If a
required reference cannot be read, stop
the dependent decision; if it is optional, report the gap and continue only
where evidence remains sufficient.
