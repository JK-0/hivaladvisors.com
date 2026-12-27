# HiVal Advisors Website

[![CI](https://github.com/JK-0/hivaladvisors.com/actions/workflows/ci.yml/badge.svg)](https://github.com/JK-0/hivaladvisors.com/actions/workflows/ci.yml)
[![License: All rights reserved](https://img.shields.io/badge/license-all%20rights%20reserved-lightgrey)](LICENSE)
[![Python 3.12](https://img.shields.io/badge/python-3.12-3776ab?logo=python&logoColor=white)](https://www.python.org)
[![Django 5.1](https://img.shields.io/badge/django-5.1-0c4b33?logo=django&logoColor=white)](https://www.djangoproject.com)
[![Cloud Run](https://img.shields.io/badge/Google%20Cloud-Run-4285f4?logo=googlecloud&logoColor=white)](https://cloud.google.com/run)
[![Live: hivaladvisors.com](https://img.shields.io/badge/live-hivaladvisors.com-2a9d4b)](https://hivaladvisors.com)

The website of HiVal Advisors, a financial advisory firm: **https://hivaladvisors.com**.

Django site with service pages, a team page and **PDF "Insights"**: staff upload a PDF in the admin, and the site shows it with an automatically generated preview image.

**📘 [Full manual](docs/MANUAL.md)**: site map, architecture, flows, configuration, deployment, operations, security and known issues.

---

<a id="cloud-cost"></a>

## ☁️ Cloud architecture and cost: ≈ $0 a month

> The site runs inside **Google Cloud's and Neon's free tiers**. The only regular cost is the yearly domain.

```mermaid
flowchart LR
    V["Visitors + staff"] --> D["hivaladvisors.com<br/>(GoDaddy DNS)"]
    D --> CR
    subgraph GCP["Google Cloud · us-central1"]
        CR["Cloud Run<br/>Django + Gunicorn + WhiteNoise<br/>scale to zero · max 2 instances"]
        GCS[("Cloud Storage<br/>PDFs + previews")]
    end
    CR --> NEON[("Neon Postgres<br/>serverless")]
    CR <--> GCS
    DEV["./deploy.sh"] -- "Cloud Build → Artifact Registry → deploy" --> CR
```

| Component | Service | Monthly cost |
|---|---|---|
| Web server | Cloud Run (2M requests, 180k vCPU-s, 360k GiB-s free) | **$0** |
| PDFs and previews | Cloud Storage, us-central1 (5 GB free) | **$0** |
| Database | Neon Free (scale to zero) | **$0** |
| Builds and images | Cloud Build (2,500 min free) · Artifact Registry (keeps 2 images, ≈ 0.16 GB of 0.5 GB free) | **$0** |
| HTTPS | Cloud Run domain mapping | **$0** |
| **Total** | | **≈ $0 + yearly domain** |

**Why it's cheap:** nothing runs between visits (scale to zero); at most 2 instances, so spikes can't run up a bill; static files come from the container (no CDN); PDFs load straight from Cloud Storage; and old images are cleaned up automatically. Details and a comparison with VPS and Cloud SQL hosting: **[manual, section 10](docs/MANUAL.md#10-cloud-architecture-and-cost)**.

---

## Quick start (local)

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
sudo apt-get install -y poppler-utils   # PDF previews
cp .env.example .env                    # DEBUG=True: SQLite + local media folder
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver              # http://localhost:8000 · admin at /admin/
```

## Configuration

All settings come from environment variables: `.env` locally (git-ignored), and Cloud Run environment variables in production. See [`.env.example`](.env.example).

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Django secret key (required in production) |
| `DEBUG` | `True` for local development |
| `ALLOWED_HOSTS` | Comma-separated host names |
| `DATABASE_URL` | Neon PostgreSQL connection string (SQLite if unset) |
| `GS_BUCKET_NAME` | Cloud Storage bucket for uploads (`./media` if unset) |
| `CSRF_TRUSTED_ORIGINS` | HTTPS origins allowed to submit forms |

**Never commit `.env`, `databaseconnection.txt` or `db.sqlite3`.** They're all in `.gitignore`.

## Deploy

```bash
./deploy.sh
```

It builds the image with Cloud Build, then deploys it to Cloud Run (project `hivaladvisors-com`) with the settings from `.env`. It needs the `gcloud` CLI with a configuration named `hivaladvisors`. Database migrations are run separately. See [manual, section 9](docs/MANUAL.md#9-deployment).

## Project structure

```
hivaladvisors/   Django project (settings read .env)
app/             Pages, PDFBlog model, admin
templates/       Page templates
static_root/     Theme assets served by WhiteNoise
docs/MANUAL.md   Full manual
deploy.sh        Build and deploy to Cloud Run
```

## License

**All rights reserved.** This code is published for reference only; see [LICENSE](LICENSE). The design template and bundled libraries keep their own licences.

## Credits

Design based on the [Impact](https://bootstrapmade.com/impact-bootstrap-business-website-template/) template by BootstrapMade (see `Readme.txt` and its licence).
