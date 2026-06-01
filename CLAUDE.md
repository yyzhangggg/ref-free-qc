# Quebec Self-Pay Medical Test Finder

## Project
Trilingual (EN/FR/ZH) web app listing Quebec self-pay medical testing clinics.
Users search for tests without GP referral. All data reviewed by admin before going live.

## Stack
- Backend: Django 5 + Django REST Framework + PostgreSQL
- Frontend: React 18 + Vite + TailwindCSS
- Structure: monorepo `/backend` + `/frontend`
- Infra: Cloud Run + Cloud SQL (us-central1) + Vercel + Cloudflare

---

## Phase 1 — Scaffold

Create monorepo structure:
```
quebec-health-finder/
  backend/
  frontend/
  docker-compose.yml
  .env.example
```

**Backend:** Django 5 project with apps `clinics`, `submissions`, `analytics`. Install: django, djangorestframework, psycopg2-binary, django-environ, django-modeltranslation, django-cors-headers.

**Frontend:** Vite + React 18. Install: tailwindcss, axios, react-router-dom, @tanstack/react-query, i18next, react-i18next.

**Docker Compose:** three services — `db` (postgres:16), `backend` (:8000), `frontend` (:5173). Vite proxies `/api` to backend.

**Done when:** `docker-compose up` starts without errors.

---

## Phase 2 — Data Models

### Clinic
- `name`, `description` — translatable EN/FR/ZH
- `address`, `city`, `postal_code`, `province` (default QC)
- `phone`, `website`, `email`
- `source_url` — required
- `scraped_at`, `submitted_at`
- `status` — choices: `pending`, `approved`, `rejected`, `needs_review`
- `reviewed_by` (FK User), `reviewed_at`
- `rejection_reason`, `admin_notes`
- `latitude`, `longitude` — optional

Rule: on save, if `status=approved` and `updated_at` > 90 days old → set `needs_review`.

### TestType
- `slug` (unique), `name` (translatable EN/FR/ZH), `description` (translatable EN/FR/ZH)

### ClinicTest
- FK to Clinic, FK to TestType
- `price_cad` (nullable), `price_notes`
- `requires_referral` (bool, default False) — if True, never return in public API
- `source_url`, `last_verified`
- Unique together: `(clinic, test_type)`

### PublicSubmission
- `submitter_name`, `submitter_email` (optional)
- `clinic_name`, `address`, `website`, `phone`
- `tests_offered` (text), `source_url`, `notes`
- `status` — choices: `new`, `converted`, `rejected`
- `reviewed_by`, `converted_to` (FK Clinic, nullable)

### ApiEvent
- `event_type` — choices: `search`, `clinic_view`, `submit_form`
- `created_at`
- `search_query`, `city_filter`, `test_filter`, `results_count`
- `clinic_id`, `clinic_name`
- `lang`
- No PII. Read-only — no one edits events manually.

**Done when:** all migrations run, superuser created.

---

## Phase 3 — Django Admin

Customize Django Admin as the primary review interface. No separate admin frontend.

**Clinic admin:**
- List: name, city, status badge (colored), test count, source link (new tab), scraped_at, reviewed_by
- Filters: status, city. Search: name, address
- Inline: ClinicTest (tabular)
- Bulk actions: Approve (sets status + reviewed_by + reviewed_at), Reject, Flag for re-review
- `admin_notes` and `rejection_reason` visible in admin only, never in public API

**PublicSubmission admin:**
- Bulk action: "Convert to clinic" — creates Clinic with status=pending, marks submission as converted
- Bulk action: Reject

**ApiEvent admin:**
- Read-only list. No add/change/delete for anyone.

**Staff management:**
- Super Admin creates staff via `/admin/auth/user/`
- Staff: `is_staff=True`, `is_superuser=False`
- Staff permissions: view/change Clinic, ClinicTest, PublicSubmission only
- Staff cannot: manage users, delete clinics, view ApiEvent

**Management command** `create_admin_accounts`:
- Args: `--admin1-email`, `--admin1-password`, `--admin2-email`, `--admin2-password`
- Admin 1 = superuser. Admin 2 = staff with restricted permissions.
- Uses get_or_create (safe to re-run).

**Done when:** login works, approve/reject works, staff permissions enforced.

---

## Phase 4 — REST API

All under `/api/`. No auth required for public endpoints.

| Method | URL | Notes |
|--------|-----|-------|
| GET | `/api/clinics/` | Approved only. Supports `?search=`, `?city=`, `?test_type=` |
| GET | `/api/clinics/<id>/` | 404 if not approved |
| GET | `/api/test-types/` | For filter dropdowns |
| POST | `/api/submit/` | Public submission |
| GET | `/api/admin/analytics/` | Staff only. 30-day summary |

Rules:
- `requires_referral=True` tests excluded from all public responses
- List serializer: name, city, test_count, min_price, coordinates
- Detail serializer: all fields except admin_notes, rejection_reason, source_url
- Log ApiEvent on every search and clinic view — wrap in try/except, never break the response
- Analytics returns: totals (searches, clinic_views, submissions), top 10 searches, top 10 clinics viewed, live/pending counts

**Done when:** endpoints return correct data, 404 for non-approved, analytics requires staff auth.

---

## Phase 5 — Frontend

### Structure
```
src/
  api/clinics.js
  components/  SearchBar, ClinicCard, TestBadge, LanguageSwitcher
  pages/       HomePage, ClinicDetailPage, SubmitPage
  i18n/        en.json, fr.json, zh.json, index.js
```

### i18n rules
- All user-facing strings use i18next translation keys — no hardcoded text
- Translate: search UI, clinic card labels, submit form, nav links into EN, FR, and ZH
- Language stored in localStorage
- LanguageSwitcher in header cycles through EN → FR → ZH

### Pages

**HomePage:** header + search bar (text + city + test type filters) + results count + ClinicCard grid + pagination. Search state synced to URL params.

**ClinicCard:** clinic name, city, address (first line), up to 3 test badges with prices, "No referral needed" badge, min price or "Call for pricing", link to detail page.

**ClinicDetailPage:** full clinic info, all tests with prices, website button. No source_url or admin fields shown.

**SubmitPage:** form with clinic name, address, phone, website, tests offered (textarea), source URL. POST to `/api/submit/`. Show success on 201, field errors on 400. No login required.

**Done when:** all pages load, search syncs to URL, language switcher works, submit posts.

---

## Phase 6 — Seed Data & Scrapers

**Test type fixture** (`clinics/fixtures/test_types.json`):
Load 8 test types with EN + FR + ZH names: Blood panel, Thyroid panel, STI screening, Vitamin D, Cholesterol panel, Hormone panel, Heavy metals, Food allergy panel.
Run: `python manage.py loaddata clinics/fixtures/test_types.json`

**Scraper scaffold** (`backend/scraper/`):
- `base.py` — BaseClinicScraper: `scrape()` returns list of ScrapedClinic dataclasses, `save_to_db()` uses get_or_create on source_url (no duplicates), always saves as status=pending
- `sources/` — one file per source site
- Management command `run_scrapers` — runs all scrapers, reports new clinics queued

**Management command** `flag_stale`:
Sets status=needs_review on all approved clinics with updated_at older than 90 days.

**Done when:** fixtures load, run_scrapers exists, flag_stale works.

---

## Phase 7 — QA Checklist

- [ ] No approved clinic without source_url
- [ ] requires_referral=True tests absent from all public API responses
- [ ] flag_stale changes status after 90 days
- [ ] No duplicate clinics for same source_url
- [ ] GET /api/clinics/ returns approved only
- [ ] GET /api/clinics/<id>/ returns 404 for non-approved
- [ ] POST /api/submit/ with missing clinic_name returns 400
- [ ] GET /api/admin/analytics/ returns 403 for unauthenticated
- [ ] ApiEvent logged on every search and clinic view
- [ ] Staff cannot access /admin/auth/user/
- [ ] Staff cannot delete clinics
- [ ] Source URL opens in new tab in admin
- [ ] Search state preserved on page refresh
- [ ] Language switcher toggles all strings
- [ ] Submit form shows success and clears after POST

---

## Phase 8 — Deployment

### Infrastructure
```
User → Cloudflare (free) → Vercel (frontend)
                         → Cloud Run (backend, us-central1)
                               → Cloud SQL PostgreSQL 16 (private IP, us-central1)
```

### GCP setup
- Region: `us-central1` for everything
- Enable: Cloud Run, Cloud SQL Admin, Secret Manager, Artifact Registry, Cloud Build
- Cloud SQL: `db-f1-micro`, PostgreSQL 16, 10GB, daily backup, private IP only
- All secrets in Secret Manager (DJANGO_SECRET_KEY, DB_PASSWORD, DATABASE_URL)

### Backend container
- python:3.12-slim, gunicorn 2 workers, port 8080
- WhiteNoise for static files (no GCS needed at MVP)
- Collect static at build time
- Connect to Cloud SQL via Unix socket
- Read secrets from Secret Manager at startup
- Cloud Run: min 0, max 10, 512Mi memory

### Frontend (Vercel)
- vercel.json: SPA rewrite `/* → /index.html`, cache `/assets/*` 1 year
- Env var: `VITE_API_URL=https://api.your-domain.com`

### Cloudflare (free)
- `www` CNAME → Vercel (proxied)
- `api` CNAME → Cloud Run domain mapping (proxied)
- Page rules: cache `/api/clinics*` 5 min, bypass `/admin*`, force HTTPS
- SSL: Full (strict)

### Cloud Scheduler
- Weekly Monday 09:00 `America/Toronto` → call internal endpoint → trigger flag_stale

### CI/CD (GitHub Actions)
On push to main: build + push Docker image → deploy Cloud Run → build React → deploy Vercel.
Secrets: GCP_SA_KEY, VERCEL_TOKEN, VERCEL_ORG_ID, VERCEL_PROJECT_ID.

### Cost estimate
Cloud SQL ~$15–20 CAD/month. Everything else ~$0–5. Total ~$15–25 CAD/month.

**Done when:** both domains live, API returns data, CI/CD deploys on push.

---

## Phase 9 — Admin Accounts

Two initial accounts. Super Admin can add more staff at any time via `/admin/auth/user/`.

| Account | Role | Can do |
|---------|------|--------|
| Admin 1 | superuser | Everything |
| Admin 2+ | staff | Review clinics and submissions only |

Run `create_admin_accounts` command after first production deploy.
Store all passwords in Secret Manager. Delete the deploy job after it runs.

To add new staff: Admin 1 → `/admin/auth/user/` → Add User → set is_staff=True → assign Clinic + Submission permissions. No code changes needed.

**Done when:** both accounts created, staff permissions verified, Super Admin can add new staff.

---

## Phase 10 — Analytics

### GA4 (frontend)
- Create GA4 property, get Measurement ID
- Store as `VITE_GA_MEASUREMENT_ID` in Vercel
- Install react-ga4, initialize in main.jsx
- Track 3 events: `search` (with search_term, city_filter, test_type_filter), `view_clinic` (with clinic_id, clinic_name), `submit_clinic_form`

### ApiEvent (backend)
- Log on every GET /api/clinics/ call: query, city, test type, result count, lang header
- Log on every GET /api/clinics/<id>/ call: clinic id, name, lang header
- Always try/except — analytics must never affect API response

### Analytics endpoint
GET /api/admin/analytics/ (staff only):
30-day totals, top 10 search terms, top 10 viewed clinics, live/pending clinic counts.

### Privacy
No PII in ApiEvent. Add to privacy policy: "We collect anonymous usage statistics to improve the service."

**Done when:** GA4 fires events in browser, ApiEvent rows appear in admin, analytics endpoint returns data.

---

## Rules (never break these)

1. Nothing goes live without admin approval — all new data starts as `pending`
2. `requires_referral=True` tests never appear in public API
3. `source_url` required on every clinic
4. No user accounts for public visitors
5. All frontend strings through i18next — no hardcoded text. Translations required in EN, FR, and ZH.
6. Analytics errors must never affect API responses
7. All GCP resources in `us-central1`
8. Secrets in Secret Manager only
9. `admin_notes` and `source_url` never in public API responses
