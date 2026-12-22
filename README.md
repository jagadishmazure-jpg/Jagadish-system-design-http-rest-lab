# System Design Part 1 - HTTP, REST and TLS Concepts (Concert Ticket App)

By Aventure Cloud

In-memory REST router for NorthHarvest Tickets events/seats with HTTP methods and status codes, stateless signed-token check, and a TLS handshake concept simulation (no real cryptography claims).

Fictional data only: NorthHarvest Tickets, seat B12, example domains/IPs.
Offline, standard-library-only Python. No API keys, no cloud resources,
nothing deployed. This is a teaching simulation, not production code.

Companion: System Design Part 2 covers related building blocks from a
general platform angle; this lab stays specific to the concert ticket app.

## Run

```bash
PYTHONPATH=src python3 -m http_rest   # demo
python3 eval_gate.py              # eval gate (bypass + reject cases)
python3 -m pytest -q              # 15 tests
```

## Demo output (real run)

```text
GET /events 200
GET seats {'B12': 'available', 'B13': 'available'}
POST book B12 no token 401
POST book B12 {'seat': 'B12', 'status': 'sold'}
POST book B12 again 409
DELETE /events 405
plaintext http 403
TLS concept: True TLS1.3
  ClientHello (versions, cipher suites)
  ServerHello (chosen version/suite)
  Certificate (server identity, verified by client)
  Key exchange (shared secret derived, never sent in plaintext)
  Finished (both sides confirm) -> encrypted application data
```

## Eval gate output (real run)

```text
PASS unauthenticated booking rejected 401
PASS forged token rejected 401
PASS plaintext bypass rejected when TLS required
PASS seat double-sell rejected 409
EVAL GATE: PASS
```

## Key ideas

- REST: resources are nouns (/events/evt-1/seats/B12), methods are verbs.
- Status codes: 201 created, 401 unauthenticated, 404 missing, 405 wrong method, 409 conflict.
- Stateless auth: each request carries its token; any server instance can verify it.
- TLS concept: negotiate version, verify certificate, derive keys, then encrypt. Steps simulated only.

## Honest limits

- Simulation only: in-memory state, no network, no database, no deployment.
- Numbers come from the deterministic demo/tests above, not benchmarks.
- 15 self-written regression tests covering the behaviours in
  `tests/test_core.py` and the reject cases in `eval_gate.py`.

## Layout

- `src/http_rest/core.py` - implementation
- `src/http_rest/__main__.py` - demo (`python -m http_rest`)
- `tests/test_core.py` - pytest suite
- `eval_gate.py` - gate script, exits non-zero on any failed check
- `knowledge/notes.md` - study notes
