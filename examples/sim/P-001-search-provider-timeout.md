---
id: P-001
name: The selected search provider does not respond within the request budget
status: resolved
opened: 2026-11-28
aliases: [search provider timeout, request timed out, search returns nothing, search-demo-20261128T185403Z]
---

This is an invented case. The observations below come from the executed local HTTP fixture, not a production search provider.

## Attempt 2026-11-28 increase the timeout
- **Who:** example maintainer on the local search demonstration
- **What:** raised the request timeout from 0.15 seconds to 0.75 seconds
- **Why:** test whether the selected provider is merely slow before changing the route
- **Predicted:** the search request completes within the higher timeout
- **Observed:** fixture run search-demo-20261128T185403Z; the request still timed out; 0/1 predicted checks passed
- **Fixed:** none
- **Missed:** the search request completes within the higher timeout
- **Open:** none
- **Kept:** replaced by Attempt 2026-11-28 switch the provider
- **Links:** [Executed fixture evidence](../evidence/search-switch.json); [Reproduce the scenario](../reproduce_search_case.py)
- **Backfilled:** no

## Attempt 2026-11-28 switch the provider
- **Who:** example maintainer on the local search demonstration
- **What:** sent the same request to the fixture's responsive provider, with the same higher timeout
- **Why:** the first provider remains unresponsive; increasing the waiting period did not restore service, so the provider route is the useful variable to change
- **Predicted:** the request completes; the expected knowledge document is returned
- **Observed:** fixture run search-demo-20261128T185403Z; 2/2 predicted checks passed, including the expected document in the actual HTTP response
- **Fixed:** the request completes; the expected knowledge document is returned
- **Missed:** none
- **Open:** none
- **Kept:** yes
- **Links:** [Executed fixture evidence](../evidence/search-switch.json); [Reproduce the scenario](../reproduce_search_case.py)
- **Backfilled:** no
