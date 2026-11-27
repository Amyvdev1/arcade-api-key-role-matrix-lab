# API-key role-matrix regression harness for Arcade.dev

Independent engineering lab by Amy Villa. **Not affiliated with or endorsed by Arcade.dev.** It cites public issues and status updates by link; the reporters and maintainers did that work, and this repository does not claim to have discovered any of it. The goal is the fix side: reconciliation, safe repair and regression tests.

> **This is a model, not Arcade.dev's product.** The code here re-creates the failure path *as it is described in the public sources below*, plus a read-only reconciler and a guarded alternative. Nothing in this repository was run against Arcade.dev's code, service, API or infrastructure. Numbers below are measurements of this model, not of Arcade.dev.

## The problem (public sources, checked 27 Nov 2026)

| What the source describes | Source | Date (UTC) | Status on 27 Nov 2026 |
|---|---|---|---|
| Status incident 'API key roles not enforced on some project routes': restricted-role keys (Tool Executor, Platform Manager) could take higher-permission actions inside their own project between 15 Nov 10:40 UTC and 17 Nov 04:49 UTC; no cross-project access; fixed | [link](https://status.arcade.dev/incidents/jg4qf2f3tydw) | 2026-11-15 to 2026-11-17 | RESOLVED (fixed) |

An authorization regression left a ~42-hour window where restricted API-key roles weren't enforced on some project routes. Arcade fixed it and told customers to review configuration changes made with restricted keys.

## What this lab models
A miniature project-scoped API with three key roles (two named in the incident; routes illustrative), a harness that derives every expected answer from the declared policy and compares it with the live answer, and a read-only window audit over an access log.

Approach, in three parts (the same pattern as the [Inngest Run Integrity Auditor](https://github.com/Amyvdev1/inngest-run-integrity-audit)):
1. **Reproduce** the described failure deterministically (seeded, no network beyond 127.0.0.1).
2. **Reconcile** read-only: compare what was accepted or promised with what actually happened, and sort every item into named buckets.
3. **Repair safely** where it applies: a deduplicated plan pinned to a SHA-256 digest, approved by someone other than the proposer, with an expiry, and idempotent when applied again.

## Run it
Requirements: Python 3.10 or newer. Standard library only; nothing to install. No credentials, accounts or containers.

```bash
python3 -m unittest -v && python3 run_lab.py
```
Outputs land in `results/` (`test-output.txt`, `run-output.txt`, `measurements.json`). The committed copies are from the run on 27 Nov 2026.

## Measured results (this model, 27 Nov 2026)
- 7/7 tests pass (2 negative: fully enforced app has 0 violations, unrestricted keys and allowed actions are never flagged; plus a deny-by-default test that fails when deny-by-default is disabled).
- Correct app: 18 route x role cases, 0 violations, 0 cross-project non-404s. Two routes with the role middleware missing: 3 violating cases caught. A new route that isn't in the policy: caught (3 cases). Deny-by-default turns the regression back to 0 violations.
- Window review on a synthetic 5,000-event log (regression live only inside the window): 553 restricted-key overreach events across 40 keys flagged; 0 flagged outside the window.

## Tests, including negative tests
7 tests in total. Negative tests (things that must **not** be flagged, or must be refused):
- `test_lab.py`: test_negative_fully_enforced_app_has_zero_violations
- `test_lab.py`: test_deny_by_default_closes_unenforced_routes
- `test_lab.py`: test_negative_unrestricted_key_and_allowed_actions_not_flagged

## NOT TESTED
- Not run against Arcade's API, route table or audit logs; routes and permission names are illustrative.
- The approval module isn't used in this lab (this lab is about authorization, not replay).
- Not run against Arcade.dev's product, staging or production in any form.

## Related work
- [Inngest Run Integrity Auditor](https://github.com/Amyvdev1/inngest-run-integrity-audit): the same reconcile-and-safe-replay pattern, measured against a real self-hosted Inngest server ([case study](https://amy-villa-signal-gallery.vercel.app/projects/inngest-run-integrity-audit)).

## License
MIT. See `LICENSE`.
