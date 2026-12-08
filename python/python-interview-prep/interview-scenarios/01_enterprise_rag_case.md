---
skill: python-genai
---
# Enterprise AI architecture case study

### Q1 [architect] How would you serve cited RAG answers when document permissions can change mid-request?
qid: tenant-rag-permission-change
roles: architect, genai engineer
objective: design
tags: RAG, embeddings, evaluation, multi-tenant, AI governance

**Start here: the concepts**
A retrieved chunk can become unauthorized while the model is composing a reply. Recheck authorization before releasing derived content and account for any tokens already streamed to the caller.

**The live scenario**

Employees query internal policies. A tenant administrator can revoke a document while an answer is being generated. The service must attribute every factual answer and enforce access at delivery.

**What the interviewer probes**

Which component authorizes retrieval? How do caches, stale indexes and streaming affect the guarantee?

**How I answer**

Use a Python query service, tenant-partitioned retrieval index, policy service and model gateway. Store document(tenant, id, revision), chunk(tenant, document_id, revision, ordinal, embedding) and grant(tenant, principal, document_id). POST /answers takes a question. Derive tenant and principal from authentication. Retrieve candidate IDs, authorize against current grants, then load permitted text. Treat retrieved passages as data. Buffer the draft, validate citations against supplied chunks and check grants again immediately before delivery. Define the authorization instant explicitly. Bytes already delivered cannot be recalled. On failed authorization discard the draft.

```mermaid
sequenceDiagram
    Client->>Query: POST /answers
    Query->>Index: Candidate IDs within tenant
    Query->>Policy: Check grants
    Query->>Gateway: Generate from permitted chunks
    Query->>Policy: Recheck cited and supplied documents
    Query-->>Client: Answer with revision-specific citations
```

**Trade-offs**

An isolated index per tenant simplifies boundaries and raises minimum capacity cost. A shared partitioned index requires cross-tenant isolation tests. Budget input tokens per query, cap retrieval depth, and batch embeddings by revision. Evaluate authorization failures, retrieval recall, unsupported claims and p95 latency separately. Shadow-test the new retriever on authorized fixtures before rolling it out.

**60-second answer**

I bind retrieval to the authenticated tenant, authorize the evidence and check access again at delivery. I preserve document revisions in citations so reviewers can reproduce what the model saw.
