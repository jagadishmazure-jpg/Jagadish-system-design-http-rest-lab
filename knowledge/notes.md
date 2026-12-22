# Notes - System Design Part 1 - HTTP, REST and TLS Concepts (Concert Ticket App)

By Aventure Cloud

- REST: resources are nouns (/events/evt-1/seats/B12), methods are verbs.
- Status codes: 201 created, 401 unauthenticated, 404 missing, 405 wrong method, 409 conflict.
- Stateless auth: each request carries its token; any server instance can verify it.
- TLS concept: negotiate version, verify certificate, derive keys, then encrypt. Steps simulated only.
