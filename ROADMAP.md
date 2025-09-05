### Project: TruePaper

### Additional pragmatic APIs (beyond the core 15)

- **Sessions and tokens**
  - POST `/auth/rotate` — rotate refresh tokens (improves session security)
  - GET `/auth/me` — return current user profile and roles
- **Organizations/teams**
  - GET/POST `/orgs`, GET `/orgs/{id}`, POST `/orgs/{id}/members`
- **Tags/annotations**
  - GET/POST `/documents/{id}/tags`, DELETE `/documents/{id}/tags/{tag}`
  - POST `/documents/{id}/notes` — analyst notes, immutable audit trail
- **Storage presigned URLs** (S3-compatible)
  - POST `/storage/presign` — return PUT/GET presigned URL for uploads/downloads
- **Exports**
  - POST `/exports` — async export CSV/JSON of search results (Celery task)
  - GET `/exports/{id}` — status/download link
- **Admin utilities**
  - POST `/admin/reindex` — trigger background reindex (guarded by staff RBAC)
  - POST `/admin/recompute-features/{document_id}` — rebuild features for drift/debug
- **Model management** (future-safe, minimal)
  - GET `/models` — list deployed models + versions
  - POST `/models/switch` — switch active model (RBAC: admin)

All endpoints versioned under `/api/v1/*`. Stick with consistent pagination (`limit`, `offset`), filtering (`?status=...&q=...`), and sorting (`?sort=-created_at`).

---

### Best-practice quick wins (no overengineering)

- **Rate limiting/throttling**
  - Use DRF throttling: per-user and per-IP (`AnonRateThrottle`, `UserRateThrottle`), env-configurable
  - Burst + sustained buckets (e.g., `100/min`, `1,000/hr`) and stricter for file uploads
- **Caching**
  - Redis-backed cache for: `/search`, `/reports/summary`, idempotent GETs; set short TTL (30–120s)
  - Use `ETag`/`Last-Modified` with DRF mixins; enable gzip/br compression in gateway (Nginx)
- **Pagination and lazy loading**
  - Enforce pagination defaults (`limit=25`); frontend infinite scroll for large lists
  - Defer heavy sections in detail pages (extractions, audit) behind separate GETs
- **Idempotency + dedupe**
  - Support `Idempotency-Key` header for POST operations that enqueue tasks (documents, exports)
  - Celery task dedup via Redis keys; set soft/hard time limits and retries with jitter
- **Validation and security**
  - Pydantic/DRF serializers for request validation; file type and size caps on uploads
  - RBAC scopes per endpoint; explicit allowlists for admin utilities
  - Secure headers and strict CORS; secrets via env; read-only database user for reads if needed
- **Observability**
  - Structured JSON logging; request IDs; Celery task IDs propagated
  - Health endpoints: `/health` (readiness/liveness including DB/Redis/migrations)
  - Metrics: Prometheus exporter for Django + Celery (requests, errors, task durations)
- **API documentation**
  - OpenAPI via `drf-spectacular` or `drf-yasg`; Swagger UI at `/api/schema/swagger` (auth-protected)
  - Example requests/responses for critical flows (upload, processing, evaluation)
- **Admin panel**
  - Django admin enabled for `User`, `Document`, `Case`, `AuditEvent`, with list filters/search
  - Staff-only, login required; read-mostly with safe actions (recompute, reindex)
- **Data hygiene**
  - Postgres: essential indexes (`(status, created_at)`, GIN on `tags`, partial indexes for open cases)
  - Audit table partitioning by month if volume grows; VACUUM/ANALYZE schedule
- **Storage**
  - S3-compatible storage driver; lifecycle policy for raw uploads; virus scan hook (clamav container optional)

---

### Updated 8-week roadmap (backend/data-first, containerized)

| Week | Focus | Key deliverables | Priority |
|---|---|---|---|
| 1 | Infra baseline | Docker Compose: Postgres, Redis, Django API, Celery worker, Flower, Nginx gateway; `/health` | P0 |
| 2 | Auth + RBAC | JWT auth, roles/permissions, `/auth/login`, `/auth/refresh`, `/auth/me`, throttling baseline | P0 |
| 3 | Data model | Schemas for users, orgs, documents, cases, audit; migrations; core indexes | P0 |
| 4 | Document ingest | `/documents` CRUD, `/documents/{id}/upload`, presigned URLs, validation, list/filter/pagination | P0 |
| 5 | Async pipeline | Celery chain (OCR→NLP→features), `/processing/*` status; Redis cache; task retries/timeouts | P0 |
| 6 | Fraud evaluation | `/fraud/evaluate`, rules scaffold + model inference; `/models` list; metrics/logging | P1 |
| 7 | Audit + search | Full audit logging; `/audit/logs`; `/search`; admin panel with safe actions; rate limits tuned | P1 |
| 8 | Reporting + docs | `/reports/summary`; exports (`/exports`, `/exports/{id}`); OpenAPI/Swagger; Nginx gzip/caching | P2 |

Notes
- Frontend starts after Week 4 and progressively “hugs” backend APIs (forms, lists, detail)
- Optional GPU container for model acceleration can be introduced in Week 5–6 without API changes
- Keep feature flags around OCR/NLP to allow swapping spaCy/Tesseract implementations

---

### Environment and operations (concise defaults)

- **Compose services**: `api`, `worker`, `redis`, `db`, `nginx`, `flower`
- **Ports**: expose only `nginx:80` externally; others internal network only
- **Secrets**: env files + Docker secrets; no secrets in images
- **Migrations**: run on API startup; block readiness until complete
- **Backups**: nightly Postgres dump; S3 bucket with retention
- **SLOs**: p95 API < 300ms for cached GETs; pipeline SLA < 5m per doc (baseline)

### Week-by-week implementation (TruePaper)

Principles
- Backend-first; frontend starts only after core APIs are stable and tested.
- Keep scope tight; ship vertical slices that are testable each week.
- Everything runs in Docker; single external port via Nginx.

Week 1 — Infra baseline (P0)
- APIs delivered: `/health`
- DB/model: none
- Ops: Docker Compose (`db`, `redis`, `api`, `worker`, `flower`, `nginx`), root `.env`, `backend/.env`, PowerShell scripts (`scripts/up.ps1`, `scripts/down.ps1`), Nginx proxy with gzip and sane timeouts
- Implementation:
  - Django project scaffold, Gunicorn entry, Whitenoise
  - Celery app and worker wiring (Redis broker/backend)
  - Basic JSON logging and container health checks
- Tests (acceptance):
  - `GET /health` returns `{ "status": "ok" }` via `http://localhost:8080/health`
  - `docker compose ps` shows all services healthy

Week 2 — Auth + RBAC + Throttling (P0)
- APIs delivered: `POST /api/v1/auth/login`, `POST /api/v1/auth/refresh`, `GET /api/v1/auth/me`
- DB/model: use built-in `User`, add `Group` roles (RBAC baseline)
- Ops: DRF + SimpleJWT, throttling defaults (Anon/User), secure headers/CORS baseline
- Implementation:
  - JWT auth, permission classes, group-based role checks
  - Add audit middleware scaffold hook (no persistence yet)
- Tests:
  - `/auth/me` requires Bearer token (401 without), login/refresh flows working

Week 3 — Core Data Model (P0)
- APIs delivered: none new (foundation week)
- DB/model:
  - `Organization`, `UserProfile (org)`, `Document (status, metadata, tags)`, `Case (document FK, risk)`
  - `AuditEvent` table schema (actor, action, resource, ts)
  - Indexes: `(status, created_at)`, partial on open `Case`, GIN for `tags`
- Ops: migrations, admin registrations with list filters/search
- Implementation:
  - Model definitions, migrations, admin list/search views
- Tests:
  - Migrations apply cleanly; admin lists show models and filters

Week 4 — Document ingest (P0)
- APIs delivered:
  - `POST /api/v1/documents` (create metadata)
  - `POST /api/v1/documents/{id}/upload` (multipart) and `POST /api/v1/storage/presign` (optional)
  - `GET /api/v1/documents`, `GET /api/v1/documents/{id}`
  - `GET/POST /api/v1/documents/{id}/tags`, `POST /api/v1/documents/{id}/notes`
- DB/model: `Document` statuses (`uploaded`, `processing`, `processed`, `failed`), tags/notes tables if normalized
- Ops: file type/size validation, pagination defaults, simple filename/metadata search
- Implementation:
  - Storage abstraction local; presign path ready for S3-compatible backends
- Tests:
  - Upload succeeds and sets status `uploaded`; list supports `?status=&limit=&offset=`

Week 5 — Async processing pipeline (OCR → NLP → Features) (P0)
- APIs delivered:
  - `POST /api/v1/processing/{document_id}/start`
  - `GET /api/v1/processing/{document_id}/status`
  - `GET /api/v1/processing/{document_id}/extractions`
- DB/model: store OCR text, entities/features linked to `Document`
- Ops: Celery chains, retries with jitter, soft/hard time limits; Redis cache short TTL for status GETs
- Implementation:
  - Optional engines (Tesseract/spaCy) behind flags; mock pipeline acceptable to verify flow
- Tests:
  - Start enqueues tasks; status advances across stages; extractions returns structured output

Week 6 — Fraud evaluation + Model management (P1)
- APIs delivered:
  - `POST /api/v1/fraud/evaluate/{document_id}` (score, reasons)
  - `GET /api/v1/models` (list versions)
  - `POST /api/v1/models/switch` (admin-only)
- DB/model: `FraudResult` linked to `Document` (score, reasons, model_version)
- Ops: metrics for eval duration/outcomes; idempotency-key on enqueue
- Implementation:
  - Simple rule engine scaffold + model inference placeholder; response schema stable
- Tests:
  - Deterministic evaluation for a sample doc; RBAC enforced on model switch

Week 7 — Audit logging + Search + Admin actions (P1)
- APIs delivered:
  - `GET /api/v1/audit/logs` (filters by actor/resource/action/time)
  - `GET /api/v1/search` (docs/cases text + field filters)
  - `POST /api/v1/admin/reindex` (staff only)
  - `POST /api/v1/admin/recompute-features/{document_id}` (staff only)
- DB/model: audit table populated by middleware; simple search index or SQL LIKE with GIN where applicable
- Ops: throttle tuning; structured JSON logs w/ request IDs
- Implementation:
  - Middleware writes audit entries for sensitive endpoints; admin safe actions guarded
- Tests:
  - Audit entries created; search returns expected results; staff-only endpoints locked down

Week 8 — Reporting + Exports + API docs (P2)
- APIs delivered:
  - `GET /api/v1/reports/summary` (cached aggregates)
  - `POST /api/v1/exports`, `GET /api/v1/exports/{id}` (async CSV/JSON)
  - OpenAPI schema + Swagger UI at `/api/schema/swagger` (auth-protected)
- DB/model: `ExportJob` table (status, type, filters, link)
- Ops: Nginx gzip/caching; DRF ETag/Last-Modified for common GETs
- Implementation:
  - Redis cache TTL 30–120s for heavy summaries; Celery export task
- Tests:
  - Reports warm <300ms; export end-to-end completes and downloads

Week 9 — Notifications + Webhooks (P2)
- APIs delivered:
  - `GET/POST /api/v1/notifications/subscriptions`
  - `POST /api/v1/webhooks/test` (verification ping)
- DB/model: `Subscription` (event_type, target_url, secret)
- Ops: signed webhook payloads; retry with backoff on failure
- Implementation:
  - Trigger events on state changes (processed, fraud_evaluated)
- Tests:
  - Subscriptions can be created; test webhook sends/validates signature

Week 10 — Hardening + Ops polish (P2)
- Scope: performance, reliability, and maintainability
- Items:
  - Backups (nightly Postgres dump + retention), VACUUM/ANALYZE schedule
  - Health/readiness checks cover DB/Redis/migrations; Prometheus metrics for Django + Celery
  - Security headers, strict CORS, secrets via env/secrets
  - Rate-limit reviews and 429 response patterns; idempotency on enqueue endpoints
- Tests:
  - Load test sample scenarios; SLO checks; restore-from-backup dry run

Frontend phase (post-backend)
- Start after Week 8 once core APIs stabilize.
- React app (forms, lists, details) that “hugs” backend APIs:
  - Auth flow (login/refresh), documents list/detail/upload, processing status live polling, fraud results view
  - Audit/search pages, reports summary, export trigger/status
  - Admin-only views for safe actions
- Performance: pagination + infinite scroll; optimistic updates only where safe

Notes
- Optional GPU container can be introduced in Week 5–6 for inference without API changes.
- Storage can switch to S3-compatible by swapping driver; presign API remains the same.
- Keep feature flags for OCR/NLP engines to avoid vendor lock-in.

### Week 4 — Completion notes (TruePaper)
- Delivered endpoints:
  - Documents: `GET /api/v1/documents` (pagination: limit/offset, filter: status)
  - Create: `POST /api/v1/documents/create`
  - Detail: `GET /api/v1/documents/{id}`
  - Upload: `POST /api/v1/documents/{id}/upload` (env-driven max size + MIME validation)
  - Tags: `GET|POST /api/v1/documents/{id}/tags`
  - Notes: `POST /api/v1/documents/{id}/notes`
  - Presign (scaffold): `POST /api/v1/storage/presign` → 501 for now
- Data model: `DocumentNote` added (Django model + migrations)
- Tests done:
  - Auth flow, create, upload (multipart), list pagination/filter, tags add/list, notes add
  - Upload validation: missing file (400), disallowed MIME (415)
- Next (Week 5): async processing scaffold (OCR→NLP→features) with `/processing/*` endpoints, Celery chain, status caching
