# KaamSetu API

This is the first real backend for the KaamSetu marketplace, kept separate from the existing school site and browser-only demo. It uses FastAPI, PostgreSQL, Alembic migrations, and Supabase Auth JWTs. No cloud resource has been created or deployed.

## Local setup

From PowerShell:

```powershell
Set-Location backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
Copy-Item .env.example .env
docker compose up -d postgres
py -m alembic upgrade head
py -m app.seed_catalog
py -m uvicorn app.main:app --reload
```

The API listens at `http://127.0.0.1:8000`; interactive API docs are at `/docs`. The default database URL and Compose password are for local development only. Change both together if you change the local password.

## API outline

- `GET /health`, `GET /v1/service-categories`, `GET /v1/services`
- Supabase-authenticated customer routes: `POST /v1/bookings`, `GET /v1/bookings`, `POST /v1/bookings/{id}/cancel`
- Provider routes: profile submission, service-area matching, atomic booking acceptance, work start and completion
- Admin route: approve a provider profile

## Free pilot deployment

The repository-root `render.yaml` is a starter Render Blueprint for the API. Create a Supabase project, then deploy this repository in Render using that Blueprint and enter the Supabase project URL and PostgreSQL connection string when prompted. Use Supabase's session-pooler connection string if the direct database host is not reachable from Render. Configure the database URL with the `postgresql+psycopg://` driver prefix; keep its password private. After Render deploys, open its service URL ending in `/health` and wait for `{"status":"ok"}`. Render runs migrations and imports the catalog on service startup. The catalog import is safe to repeat.

The Render free API can sleep when idle and cold-start on the next request. Supabase Free has a 500 MB database limit and may pause projects after inactivity. This setup is for trying the Gaya pilot, not a service uptime promise. Review each provider's current free-tier terms; upgrading, additional traffic, SMS, and other usage can cost money.

## Authentication and roles

Set `SUPABASE_URL`, `SUPABASE_JWT_AUDIENCE` (`authenticated`), `DATABASE_URL`, and `CORS_ORIGINS` before using authenticated routes. The API verifies Supabase's JWT signature, issuer, audience, expiry, and user role. To access provider/admin routes, a trusted Supabase server-side admin process must assign `app_metadata.roles` containing `KaamSetuProvider` or `KaamSetuAdmin`. Never grant privileged roles from client-side `user_metadata` or expose a Supabase service-role key in the browser. The startup catalog seed only inserts missing categories/services, so a cold start won't reset admin edits or disabled services.

Available-job responses omit the customer's exact address, phone, and free-text notes. The assigned provider and booking owner can see booking contact details. PostgreSQL therefore contains personal data: production hosting must use private networking, TLS, encryption at rest, least-privilege access, backups, and logs that do not include request bodies or credentials.

Service catalog entries are imported from the existing demo, including its home-service categories and event vendors. Demo ratings, availability, and sample prices are deliberately not imported; prices remain quote-based until the business confirms real rates.

## Connect the browser app

After the API is healthy, fill `services-config.js` with the Render API URL, Supabase project URL, and the project's **publishable** key (the older `anon` key also works). Never put the Supabase `service_role` key in this file. Enable email/password sign-up in Supabase Auth. The browser then fetches the real catalog and uses authenticated API calls for booking creation, customer history/cancellation, and the provider workboard. Without all three public values, the page remains in local demo mode. Serve the page over HTTP (for example with `py -m http.server 3000`) rather than opening the file directly.

Run the API tests with `py -m pytest`. They use an in-memory SQLite database for fast logic checks; local/hosted runtime is configured for PostgreSQL. SMS OTP, payments, production backups/monitoring, automated provider onboarding/role granting, and production-grade availability are not included in this pilot foundation.
