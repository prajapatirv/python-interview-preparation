---
skill: architecture
---
# Reservation architecture case study

### Q1 [architect] How would you reserve the last seat when clients retry after a timeout?
qid: last-seat-reservation
roles: architect, backend
objective: design
tags: transactions, idempotency, scalability, REST

**Start here: the concepts**
Route authenticated POST /holds requests to an inventory service. Store holds(id, tenant, request_key, seat, expires_at, state) with a unique tenant/request key. Store one inventory row per seat with its current hold ID. In one transaction lock the seat, check the previous hold against database time, assign the seat and insert the hold. Resolve retried keys to the original result and reject a different payload under the same key. GET /holds/{id} checks tenant access. Confirmation checks the hold ID and expiry under the same lock and emits a payment event through a transactional outbox. A late capture enters reconciliation.

**The live scenario**

Two sales channels sell from one inventory. A hold lasts five minutes. Clients need a definite booking status even if the first response is lost.

**What the interviewer probes**

Where is the oversell invariant enforced? Can a late payment capture an expired hold?

**How I answer**

Route authenticated POST /holds requests to an inventory service. Store holds(id, tenant, request_key, seat, expires_at, state) with a unique tenant/request key. Store one inventory row per seat with its current hold ID. In one transaction lock the seat, check the previous hold against database time, assign the seat and insert the hold. Resolve retried keys to the original result and reject a different payload under the same key. GET /holds/{id} checks tenant access. Confirmation checks the hold ID and expiry under the same lock and emits a payment event through a transactional outbox. A late capture enters reconciliation.

```mermaid
sequenceDiagram
    Client->>Inventory: POST /holds with request key
    Inventory->>DB: Lock seat and commit hold
    DB-->>Inventory: Hold ID and expiry
    Inventory-->>Client: 201 with status URL
```

**Trade-offs**

Partition by event for local transactions. A popular event can overwhelm one shard. Queue requests per event and cap wait time before adding shards. Estimate cost from peak hold writes, lock wait time and expiry scans. Index outstanding holds by expiry. Canary the allocator with an invariant check for overlapping confirmed bookings.

**60-second answer**

The inventory database owns the seat. I serialize allocation on its row, make retries idempotent, and verify ownership and expiry again at confirmation. I track lock waits, abandoned holds and late captures before increasing admission limits.
