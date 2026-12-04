# Architecture and operations

## Components and data flow

The application remains a FastAPI service with a static client. The detachable stdlib core accepts iterable records and a processor with a version identifier and classify(question) method. Only the CLI adapter imports the Coach Library. The engine never calls a hosted model. A mock adapter for tests supplies ordinary dictionaries through the same boundary.

```mermaid
sequenceDiagram
    participant Job as Local sync job
    participant Bank as Coach Library
    participant DB as Knowledge SQLite
    participant Editor as Local reviewer
    participant UI as Reviewed bank
    Job->>Bank: Load configured sources and existing IDs
    Job->>DB: Fingerprint ordered inputs and read checkpoint
    loop One transaction per page
        Job->>DB: Store new revisions, membership and cursor
    end
    Job->>DB: Activate completed snapshot
    Editor->>DB: Approve one digest with evidence
    UI->>DB: Read approved active payload via API
```

The raw layer for this adapter is the repository Markdown, including its Git history. revision.payload is the immutable parser output including source path, label, sections and stable learner ID. For a future authorized remote adapter store a source-native record and its license manifest before normalization. Retention and redaction must be source-specific.

| Table or view | Key | Purpose |
|---|---|---|
| revision | digest | Full source record and processor version determine identity. Store normalized payload, concepts and exact content cluster. |
| member | snapshot, qid | Resolve an active learner ID to one revision. A removed question drops out when the next snapshot activates. |
| checkpoint | snapshot | Next sorted record offset. Changes to the input produce a new checkpoint. |
| current | singleton slot | Atomically select the complete snapshot visible to readers. |
| review | increasing event ID | Append actor, decision, evidence and UTC time for a digest. Latest decision wins. |
| candidates / published | active revision | Publication additionally requires its latest approval. Changes to content or taxonomy require a fresh decision. |

Local sync rereads the source snapshot and reuses matching revisions. A first sync performs backfill. Later syncs avoid reclassification for unchanged payloads. Memory and hashing are linear in corpus bytes. Each changed snapshot currently retains a full membership list. Operate one scheduled writer per database. In a hosted worker use source leases with fencing tokens to prevent a slow older run replacing a newer one.

## Runbook

Run from interview-coach with the repository environment active.

```sh
python -m app.knowledge sync --max-pages 1 --page-size 100
python -m app.knowledge sync
python -m app.knowledge coverage
python -m app.knowledge plan
python -m app.knowledge pilot --target 1000
python -m app.knowledge queue --limit 10
python -m app.knowledge show DIGEST
python -m app.knowledge review DIGEST approve --reviewer NAME --evidence "Version, fixture result and reference"
```

queue returns qid for the next --after cursor and digest for show/review. Inspect the full answer, attribution and evidence before approving. To retract, repeat review with reject. The CLI treats the local machine operator as trusted. Open **Review → Pilot question review** to inspect the next candidates, record validation evidence and approve or reject an active revision. The browser uses the Coach reviewer identity. In a hosted Coach with Supabase authentication, learner accounts cannot access this workflow. Open **Reviewed bank** to read approved answers. For a disposable rehearsal pass --db PATH before the subcommand. The learner API reads COACH_DATA/knowledge.db.

Use `python -m app.knowledge pilot --with-evidence` to export a reviewer packet. For each digest the report lists inline Markdown links in the stored answer, file presence under the current checkout, matching PDF child rows and historical review batches. Missing role, objective, source file and supporting reference counts summarize the packet. A local file check verifies the path only. External references need claim and edition checks. Child statuses apply to the specific child in the editorial CSV and historical batches refer to earlier reviews. Check revision-specific correctness before publication.

The pilot command outputs a JSON review packet tied to the active snapshot. It subtracts the number of distinct published clusters from the target, selects unreviewed revisions for configured coverage gaps first, then takes turns across stack, topic and experience level. Each exact cluster appears once. A shortfall means the eligible pool cannot fill the target. Use each digest with `show` to inspect the answer, check missing role or objective metadata, verify sources and record a decision. Regenerate the packet after source edits or review decisions.

The plan command evaluates the curated cells in targets.json. It recommends review when a matching unreviewed revision exists and commissioning when the cell is empty. Edit cells to combine stack, framework/concept, topic, subtopic, level, role, objective and version. Version and subtopic constraints require explicit source tags. An unspecified constraint matches any value. Covered cells sort after gaps.

For continuous local discovery run `python -m app.knowledge watch`. It syncs immediately, waits six hours after each success and retries storage errors with backoff capped at five minutes. Ctrl+C pauses the worker. Restarting resumes committed work. The sibling SQLite lock file serializes CLI imports across processes, including source enumeration. The standalone command does not install a background service.

An OS scheduler can invoke sync every six hours with the same working directory, environment and database path. Disable that trigger to pause. After a failure inspect exit status, disk capacity and mount paths, then rerun. An incomplete snapshot stays invisible. Back up the SQLite file with SQLite backup tooling and the content Git revision before migrations. Restore to a separate directory, verify integrity_check, compare counts, approvals and a sampled answer, then switch COACH_DATA during maintenance. This directory also contains coach.db, which must be backed up and restored consistently for learner progress.

## API contract

GET /api/knowledge/questions accepts stack, q (literal title substring), topic, level, objective, role, concept, after and limit (1–100, default 20). Combine supplied filters with AND. Results are ordered by stable qid. The response has items containing the reviewed question payload and next containing the last returned ID when another page exists. An empty bank returns HTTP 200 with empty items and null next. An invalid limit returns 422. Paging sees the active snapshot at each request. For immutable exports pin a snapshot in a future export job.

Reviewer endpoints include GET /api/knowledge/pilot (first 20 candidates by default, limit 1–100), GET /api/knowledge/pilot/{digest} (stored answer and evidence) and POST /api/knowledge/pilot/{digest} (decision and evidence). The server records the authenticated reviewer and returns 409 for an inactive or previously decided revision. Local single-user mode uses the existing local reviewer identity. Corrections or retractions use the CLI and append another audit event.

Proposed hosted job contracts include POST /admin/jobs with source, scope and idempotency key (202 with job ID) and GET /admin/jobs/{id} with cursor, attempt and next retry. A source permission change must also withdraw affected publications and derived indexes.

## Migration and scale

Add the sidecar database alongside the existing app. Its absence yields an empty reviewed view. Container builds copy the app package and taxonomy together. Mount persistent COACH_DATA and run sync with the same content and skills mounts as the API. Rolling back the feature means serving the previous application build and retaining the sidecar for review history.

At 10k, benchmark prefix and substring searches, concurrent reader latency, storage growth per sync and cold-start RSS. Add indexed facet columns and FTS after measuring. At 100k, stage changes by source watermark and stable ID, materialize active published IDs, batch remote calls and retain snapshots according to review and restore needs. Migrate the sidecar to PostgreSQL using a shadow import keyed by digest, compare active membership, review decisions and API output, then switch readers. Keep user interaction tables and IDs intact.
