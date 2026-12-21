# R-C Legacy research harness retirement proposal (2026-12-21 KST)

## Scope and status
The user chose to retire the active research harness after completion of the encyclopedia and production-knowledge phase. The cleanup branch moves all nine default-branch legacy workflow definitions outside .github/workflows into project/cleanup/retired_workflows, retaining their exact Git blob IDs. No research sources, original assets, evidence, registry, harness execution code, restoration scripts, or earlier commits are removed. This proposal takes effect on main only when approved and merged; the live default branch still has the old workflows.

## Observations and disposition
All nine workflows were enumerated from the default branch and individually confirmed active through GitHub workflow metadata. The upstream watcher is scheduled at 00:17 UTC / 09:17 KST. Six historical workflows contain direct pushes to main, so do not dispatch them. The legacy runtime audit and H0/H1 CI are also preserved as historical definitions, not active automation. For read-only recovery use the already verified scripts/packages, not legacy workflows.

| Workflow | Role / risk | Original blob SHA | Proposed disposition |
| --- | --- | --- | --- |
| `1-3-d-runtime.yml` | Legacy runtime audit | `fcaa66567b3a608bd33c6bb9948de32cda87e443` | archived (exact blob) |
| `f3-entry6-contact.yml` | Direct main write | `53a7c59fe68c6ad9f25ef25b38440d0ebe36c5de` | archived (exact blob) |
| `g-entry3-audit.yml` | Direct main write | `4c27bf63792d10e8106820715b0a96392833c484` | archived (exact blob) |
| `g-entry4-audit.yml` | Direct main write | `765a82f1d05749dcc3a431c29afb85bf74ff6a27` | archived (exact blob) |
| `g-entry5-audit.yml` | Direct main write | `4a1e73be34a817cd23dbb61343436a04d149be1b` | archived (exact blob) |
| `g-entry6-audit.yml` | Direct main write | `5e45d08af9a0ef5a5817ef58de151dca0c483d43` | archived (exact blob) |
| `g-global-exit-audit.yml` | Direct main write | `0a4247bf328d68f44bda5012328867def38021cf` | archived (exact blob) |
| `harness-foundation-ci.yml` | H0/H1 legacy CI and replay | `d553707b8ff41afef245a89fbb088d6b7e6627a7` | archived (exact blob) |
| `harness-upstream-watch.yml` | Scheduled release monitoring | `1733ac472e3886b237458ef3c078d06312bfd830` | archived (exact blob) |

## PR #140 scope
The encyclopedia work branch currently carries 18 workflow definitions, of which 9 are additional. The additional definitions use branch-scoped push paths (one also allows manual dispatch); their source content was inspected. They are not introduced into main by this cleanup proposal and are not modified in the historical PR. Reconcile their retirement explicitly before any future merge of PR #140:
- `.github/workflows/encyclopedia-v2-e02.yml`
- `.github/workflows/encyclopedia-v2-e03.yml`
- `.github/workflows/encyclopedia-v2-e04.yml`
- `.github/workflows/encyclopedia-v2-e05.yml`
- `.github/workflows/encyclopedia-v2-f01.yml`
- `.github/workflows/encyclopedia-v2-f02.yml`
- `.github/workflows/encyclopedia-v2-f03.yml`
- `.github/workflows/encyclopedia-v2-f04.yml`
- `.github/workflows/research-master-staging.yml`

## Merge / verification gates
- Preserve exact archived workflow bytes. No direct main push or history rewrite.
- Repository rulesets listing returned no rulesets; branch protection could not be read by this integration (403). Verify merge compatibility and required checks before merge.
- Verify that the cleanup branch no longer contains active legacy workflow paths; verify archived blobs against original SHA.
- Once the final cleanup is merged, check live workflow behavior and scheduled automation status separately. Do not confuse staging with production retirement.
- Retain final DB recovery, validation and query tooling; do not dispatch archived legacy workflows. Any future new research or historical replay must be intentionally authorized.
