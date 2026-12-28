# Roadmap and traceability

## Order

| Step | Contents | Rough size |
|---|---|---|
| Prototype | P1 to P10, then one week of real use | 7 to 9 days plus the week |
| B1 | FR-01 to FR-07 | 2 to 4 weeks |
| B2 | FR-08 to FR-14 | 2 to 3 weeks |
| B3 | FR-15 to FR-24 | 3 to 5 weeks |
| B4 | FR-25 to FR-31 | 2 to 3 weeks |
| B5 | FR-32 | Under 1 week |
| T1 to T11 | Testing and fixes | 3 to 5 weeks |
| B6 | FR-33 | Not estimated |

Sizes are full-time and rough; at 10 hours a week, about double. Prototype work counts toward B1, B2 and B4 rather than being thrown away.

## Where each audit finding is covered

| Finding | Requirement | Prototype |
|---|---|---|
| C1 supersede skips trust check | FR-01 | P1 |
| C2 supersede crosses project and entity | FR-01 | P1 |
| C3 cross-tenant ranking | FR-08 | |
| C4 ordinary questions refused | FR-09 | P3 |
| H1 revoke erases the fact | FR-05 | |
| H2 bad date breaks retrieval | FR-06 | P4 |
| H3 deleted text remains | FR-05 | |
| H4 alias collisions | FR-04, FR-11 | |
| H5 agents can delete | FR-04 | P2 |
| H6 packets cross project | FR-04 | |
| H7 broken instruction command | FR-27 | P5 |
| H8 connection self-test fails | FR-24 and the event-loop change in 04 | |
| Missed secrets and handoff guard | FR-07 | |
| Attribute case, duplicate name, session ID | FR-06 | |
| Retry after delete | FR-05 | |
| Quarantined text in library history | FR-35 | |
| Silent wrong db path | NFR-12 | |
| Traceback on remote bind | FR-26 | |
| Key file typo keeps old keys | NFR-04 | |
| Stale quickstart | FR-31 | |

## Recommended additions

| Addition | Requirement |
|---|---|
| Automatic agent integration | FR-28, FR-29, P6 |
| One command, `agm up` | FR-25 |
| Review inbox | FR-15 |
| Browse and search entities | FR-10, FR-11, P7 |
| Backup, restore, export, import | FR-02, FR-03, P8 |
| Why this result | FR-13 |
| Thin MCP wrapper | FR-30 |
| Relevance gate and speed fixes | FR-36, P9, P10 |
