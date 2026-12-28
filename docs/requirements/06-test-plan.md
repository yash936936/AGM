# Test plan

Building comes first; these run afterwards, one at a time. Fix each stage before the next, then rerun T1. Also run the existing tests after every build item.

Before retrieval changes, write 20 to 40 real questions with expected answers and freeze them.

| Stage | Covers | Pass when |
|---|---|---|
| T1 | Existing Python, UI, browser tests | All pass |
| T2 | FR-01, FR-34, FR-35: every allowed and refused transition | No path skips a rule |
| T3 | FR-04, NFR-01, NFR-02, NFR-03, NFR-08: isolation matrix | No boundary crossed |
| T4 | Audit findings C1 to C4, H1 to H8 | None reproduces |
| T5 | FR-08 to FR-14, FR-36: frozen questions, flat and graph | Targets in 01 met |
| T6 | FR-02, FR-03, FR-05, NFR-06, NFR-07, NFR-09 | Restore matches; deleted text absent |
| T7 | FR-06, FR-07, NFR-04, NFR-05 | Rejected, redacted or quarantined; no 500 |
| T8 | FR-26, NFR-16 to NFR-18 | Every error and empty state checked |
| T9 | NFR-10, NFR-11, NFR-12 | No lost or silent writes, no lock errors |
| T10 | NFR-13 to NFR-15 at 1,000, 5,000, 10,000 items | Targets met |
| T11 | FR-25, FR-27, FR-28, FR-30, FR-31, NFR-19 on a clean machine | Someone else completes it from the README |

Features not named above (FR-15 to FR-24, FR-29, FR-30, FR-32) are each tested against their "accepted when" line in T2, T3 and T8.

FR-33 gets its own plan when B6 starts.
