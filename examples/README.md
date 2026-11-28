# Example memory

These are invented scenarios, not private maintenance notes or benchmark cases.

- P-001 shows a failed attempt kept in history, then replaced by a fix. Its recorded observations come from an actual execution of the included local HTTP demonstration fixture. The providers and returned document are deliberately artificial; this is not a test of a live search service.
- P-002 remains open because no evidence has arrived. Pending is not success.

Run the read-only consistency check from the repository root:

    python3 scripts/check_sim.py examples/sim

Reproduce the search scenario:

    python3 examples/reproduce_search_case.py

The fixture starts two temporary loopback HTTP servers and closes them before exit. It makes no outbound requests and writes no files. It prints fresh JSON evidence to stdout. The recorded evidence in evidence/search-switch.json is a frozen run linked from P-001; do not overwrite it to imply that a later run happened earlier.
