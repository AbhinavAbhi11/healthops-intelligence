# Render deployment — single-owner demo

This repository can be deployed as a **single-owner portfolio demo** on Render.
It is not a multi-user or production healthcare system. Use synthetic or properly
de-identified data only. Do not upload identifiable patient information.

## Render service

- Runtime: Python
- Build command: `pip install -r requirements.txt`
- Start command: `python render_start.py`
- Health check path: `/api/health` (if the Render dashboard asks for one)
- Instance: Free is acceptable for a temporary demo; it may sleep and its local
  filesystem is ephemeral.

Set these environment variables in the Render service:

| Variable | Value |
|---|---|
| `HEALTHOPS_HOSTED_DEMO` | `true` |
| `HEALTHOPS_ENV` | `development` |
| `HEALTHOPS_HOST` | `0.0.0.0` |
| `HEALTHOPS_LLM_ENABLED` | `false` |
| `HEALTHOPS_DATA_DIR` | `/tmp/healthops-data` |
| `HEALTHOPS_BOOTSTRAP_TOKEN` | A unique random secret of at least 32 characters, required only until the first owner is created |
| `HEALTHOPS_DB_HOST` | Neon host |
| `HEALTHOPS_DB_PORT` | Neon port |
| `HEALTHOPS_DB_NAME` | Neon database name |
| `HEALTHOPS_DB_USER` | Neon application login role |
| `HEALTHOPS_DB_PASSWORD` | Neon application password |
| `HEALTHOPS_MIGRATOR_USER` | Neon migration login role |
| `HEALTHOPS_MIGRATOR_PASSWORD` | Neon migration password |

Render supplies `PORT`; do not hardcode it. Never commit database credentials
or the bootstrap token.

## Apply database migrations before first launch

From the project root on your trusted Windows machine, activate the project
virtual environment and run:

```powershell
.\.venv\Scripts\Activate.ps1
python -m alembic upgrade head
```

The migration environment reads the separate `HEALTHOPS_MIGRATOR_USER` and
`HEALTHOPS_MIGRATOR_PASSWORD` values plus the host/database fields from your
local `.env`. Verify the migration completed before opening the hosted service.
Do not use the database owner password as the application password.

## Create the first owner

1. Deploy after migrations are complete and keep a strong bootstrap token set.
2. Open the Render URL. The first-owner setup screen asks for the bootstrap key.
3. Paste the value of `HEALTHOPS_BOOTSTRAP_TOKEN` from Render's environment
   settings and create the owner account.
4. After setup succeeds, delete `HEALTHOPS_BOOTSTRAP_TOKEN` from Render's
   environment settings and save/redeploy. The server checks the database's
   setup state at startup, so subsequent restarts do not need the token.
5. Sign in with the owner credentials.

The database bootstrap function permits only the first owner. No public
registration is provided. The workspace remains a single global workspace;
do not create or share additional accounts.

## Demo limitations

- Render Free local storage is ephemeral. Uploaded datasets and analysis
  snapshots may disappear after sleep/restart/redeploy.
- Neon stores authentication and session metadata; it does not make the
  uploaded workspace persistent.
- The app is not tenant-isolated and must not be presented as production-ready.
- Keep LLM features disabled unless you deliberately configure and review them.
