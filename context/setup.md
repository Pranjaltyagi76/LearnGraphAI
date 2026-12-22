# Reproduce the demo

22 November 2026. This guide separates credential-free inspection from actual database-backed grading. Follow [readme.md](../readme.md) and [AGENTS.md](../AGENTS.md) for development policy. Commands below are PowerShell, run from the repository root unless stated otherwise.

## Toolchain and installation

The release was tested with Node.js 24.18.0, Python 3.12.10 and uv 0.12.23. Dependency versions are pinned in [frontend/package-lock.json](../frontend/package-lock.json) and [backend/uv.lock](../backend/uv.lock); use the lockfiles rather than upgrading during reproduction.

```powershell
git clone https://github.com/Pranjaltyagi76/LearnGraphAI.git
Set-Location LearnGraphAI
git rev-parse HEAD
uv sync --project backend --frozen --group dev --python 3.12
Set-Location frontend
npm ci --no-fund --no-audit
Copy-Item .env.example .env.local
Set-Location ..
```

Copy example environment files only on first setup; preserve existing private configuration. Never paste credentials into shell commands, commits or screenshots.

## No database or account required

From `backend/`, inspect a real offline analysis and reproduce both saved audits:

```powershell
uv run --frozen python -m scripts.analyze --release learngraph-full-v1 --profile demo_base_cases --explain
uv run --frozen python -m scripts.freeze_full_audit
uv run --frozen python -m scripts.evaluate_full --check ../evaluation/results/maintenance-2026-12-full-v1
uv run --frozen python -m scripts.evaluate --check ../evaluation/results/maintenance-2026-12-regression-v2
```

`--check` verifies current implementation/input hashes and exact measured outputs; a mismatch is a useful failure, not permission to regenerate a passing report. Pin the reported source revision when comparing an older archived run. The public benchmark is not independent student validation.

From `frontend/`:

```powershell
node scripts/generate-evaluation.mjs --check
npm run lint
npm run typecheck
npm run build
npm run start
```

Open `http://127.0.0.1:3000/examples`, `/methodology`, and `/evaluation`. They are bundled read-only views and work without an API. `/learn` needs live metadata to create a sandbox and shows a clearly labeled fallback when unavailable. Keep the default loopback API origin to avoid consuming public quotas during local development.

## Credential-free browser/contract tests

Stop a manually started frontend/API before the test suite so its explicit loopback fixture owns the test ports. From `frontend/` after the build:

```powershell
npx playwright install chromium
npm run test:e2e
```

The suite starts a local FastAPI contract fixture and Next production server. It exercises real browser persistence and the deterministic engine, but is **not evidence of a remote database connection**. Hosted checks are separate. From `backend/`, `uv run --frozen pytest -q` runs the backend suite; actual SQL tests skip unless a guarded local `TEST_DATABASE_URL` with a database ending `_test` is configured. [CI](../.github/workflows/ci.yml) provisions isolated PostgreSQL 17 and runs those tests without production secrets.

## Actual database-backed local loop

Use your own explicitly selected local PostgreSQL or Supabase Free project; no paid service or trial-credit dependency. Review [migration ownership](../backend/migrations/readme.md) and [recovery/reseed](recovery_runbook.md) before mutations. The recovery runbook restores **all three** exact immutable packages, including the reviewed package’s historical evaluation input. Do not seed a later summary under the same release ID.

Create `backend/.env.local` from its example only if it does not exist. Configure the owner connection privately, apply migration/seed/publication, then provision a **new restricted runtime login** only where one does not already exist. The provisioning helper refuses existing credentials; do not remove that guard to reuse a deployed database. Production runtime receives only the restricted transaction-pooled TLS URL, never the migration owner connection.

Non-secret local API configuration:

```dotenv
APP_ENV=development
ALLOWED_ORIGINS=http://127.0.0.1:3000,http://localhost:3000
RELEASE_ID=phase1-v1
ANALYSIS_RELEASE_ID=learngraph-full-v1
RETAINED_ANALYSIS_RELEASE_IDS=learngraph-review-v1
QUOTA_NAMESPACE=development
```

Set `DATABASE_URL` and `CLIENT_ID_HASH_SECRET` privately; the latter must have at least 32 random characters. Keep owner-only `MIGRATION_DATABASE_URL` out of hosted runtime configuration. From `backend/`:

```powershell
uv run --frozen python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --env-file .env.local
```

In a second terminal, run the frontend with `NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000`; rebuild after changing that value because it is embedded at build time. Require `/ready` 200 and `/api/v1/demo/release` = `learngraph-full-v1` before calling the loop live. `/ready` retains the legacy release identifier by contract.

## Troubleshooting and deployment

| Observation | Next step |
| --- | --- |
| Liveness 200, readiness 503 | Check private runtime configuration, TLS/grants, canonical hashes and quota storage; do not bypass readiness. |
| Pending answer | Keep/export the local record; retry the same snapshot manually after recovery. |
| HTTP 429 | Wait for the displayed retry window; no automatic POST retry or alternate client identity. |
| Saved analysis after refresh | Recheck explicitly before submitting fresh work. |
| Test ports already occupied | Stop your own local dev servers, then rerun the bounded suite. |
| Free database paused | Use recorded examples; the owner can resume the existing free project. No keepalive/paid fallback. |
| Old benchmark hash mismatch | Inspect the manifest and source commit; do not overwrite archived evidence. |

Deploy to the matching **Vercel Hobby project** with its existing private provider configuration, following [deployment.md](deployment.md). For the existing monorepo CLI setup, upload from the repository root with the explicit project/scope; Vercel’s configured `rootDirectory=frontend` selects the web build. Uploading from `frontend/` duplicates the path and fails. Root README alone is not authorization to write to the owner’s production database. Phase 6 changes only the frontend; pushing Git does not currently deploy it automatically.
