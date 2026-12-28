# Quality requirements

## Security

- NFR-01 Loopback only until the B6 gate passes.
- NFR-02 Tenant and project come from the key, never from the request.
- NFR-03 Every route checks scope; every change checks tier.
- NFR-04 A broken or edited key file must not leave a removed key working without a visible warning.
- NFR-05 No memory text, keys or secrets in logs or audit entries.

## Privacy

- NFR-06 Delete removes content, vectors, search rows, edges and event copies.
- NFR-07 The user can export everything stored about them.
- NFR-08 Handoff packets can be deleted, and the UI says they hold memory text.

## Reliability

- NFR-09 Writes are transactional; replay gives the same state.
- NFR-10 Two agents writing at once lose nothing.
- NFR-11 If AGM is down, the agent keeps working.
- NFR-12 Admin commands refuse a missing database path instead of creating one.

## Performance (proposed targets)

- NFR-13 Retrieval 95th percentile under 500 ms at 5,000 items.
- NFR-14 Hook adds under 1.5 s to a turn.
- NFR-15 Delete under 500 ms at 5,000 items.

## Usability and accessibility

- NFR-16 Every error says what failed and what to do.
- NFR-17 Failed loads never look like empty data.
- NFR-18 Dashboard works by keyboard and on a phone-width screen.

## Compatibility

- NFR-19 Windows and Linux, Python 3.11 to 3.14, as in current CI.
