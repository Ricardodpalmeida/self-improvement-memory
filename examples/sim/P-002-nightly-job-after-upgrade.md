---
id: P-002
name: An upgraded dependency may have broken the nightly job
status: open
opened: 2026-11-28
aliases: [nightly job fails, failure after upgrade, dependency upgrade, compatibility regression]
---

This is an invented, deliberately unresolved case. No successful production run is claimed.

## Attempt 2026-11-28 restore the compatible dependency
- **Who:** example maintainer on a demonstration nightly-job project
- **What:** pinned the dependency to the version used before the upgrade
- **Why:** the failure began after the upgrade; checking the older version distinguishes a compatibility regression from an unrelated job failure
- **Predicted:** the next nightly job completes; its regression checks pass
- **Observed:** pending
- **Fixed:** none
- **Missed:** none
- **Open:** next nightly job completes; regression checks pass
- **Kept:** yes
- **Links:** none; validation has not run
- **Backfilled:** no
