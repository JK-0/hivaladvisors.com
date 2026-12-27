# HiVal Advisors Website: Manual

How the website at **https://hivaladvisors.com** works, how to run and deploy it, what it costs, and how to maintain it.

| | |
|---|---|
| **Site** | https://hivaladvisors.com |
| **Repository** | [JK-0/hivaladvisors.com](https://github.com/JK-0/hivaladvisors.com) |
| **Stack** | Django 5.1 · Python 3.12 · Gunicorn · WhiteNoise · Bootstrap (BootstrapMade "Impact" template) |
| **Hosting** | Google Cloud Run · Google Cloud Storage · Neon PostgreSQL |
| **GCP project** | `hivaladvisors-com` (region `us-central1`) |
| **Last updated** | 27 December 2026 |

The diagrams use [Mermaid](https://mermaid.js.org), which GitHub renders automatically.

---

## Index

1. [Overview](#1-overview)
2. [Site map](#2-site-map)
3. [Architecture](#3-architecture)
4. [Key flows](#4-key-flows)
5. [Data model](#5-data-model)
6. [Code structure](#6-code-structure)
7. [Configuration](#7-configuration)
8. [Running locally](#8-running-locally)
9. [Deployment](#9-deployment)
10. [**Cloud architecture and cost**](#10-cloud-architecture-and-cost)
11. [Operations](#11-operations)
12. [Security](#12-security)
13. [Known issues and to-dos](#13-known-issues-and-to-dos)
14. [Tech stack and versions](#14-tech-stack-and-versions)

---

## 1. Overview

The website of **HiVal Advisors**, a financial advisory firm. It presents the firm's services and team, and publishes research as **PDF "Insights"**: staff upload a PDF in the admin, and the site shows it with an automatically generated preview image.

| Feature | Details |
|---|---|
| Marketing pages | Home, five service pages, team |
| Contact | Address, phone and email on the home page, with **Email us** (`mailto:`) and **Call** (`tel:`) buttons. The template's PHP contact form was removed: it never worked on Django. |
| Insights | A paginated list of PDF reports (5 per page) with preview images, plus a page per report |
| Admin | Django admin at `/admin/` to upload and manage Insights |
| PDF previews | The first page of each uploaded PDF becomes a JPEG preview automatically (pdf2image + Poppler) |
| Storage | Uploads go to Google Cloud Storage in production, or to a local `media/` folder in development |

---

## 2. Site map

| URL | View | Template | Content |
|---|---|---|---|
| `/` | `home` | `home.html` | Landing page |
| `/valuation` | `serviceValuation` | `service-valuation.html` | Valuation services |
| `/investment-research` | `serviceInvestmentResearch` | `service-investment-research.html` | Investment research |
| `/startup-advisory` | `serviceStartupAdvisory` | `service-startup-advisory.html` | Startup advisory |
| `/debt-syndication` | `serviceDebtSyndication` | `service-debt-syndication.html` | Debt syndication |
| `/financial-planning` | `serviceFinancialPlanning` | `service-financial-planning.html` | Financial planning |
| `/team` | `team` | `team.html` | Team members (defined in `app/views.py`) |
| `/insights` | `pdf_blog_list` | `pdf_blog_list.html` | List of PDF Insights, newest first, 5 per page |
| `/insights/<id>/` | `pdf_blog_detail` | `pdf_blog_detail.html` | A single Insight |
| `/admin/` | Django admin | — | Staff login and Insight management |

All pages extend `templates/base.html`, which holds the header, navigation and footer.

---

## 3. Architecture

```mermaid
flowchart LR
    V["Visitors"] --> D["hivaladvisors.com<br/>DNS at GoDaddy"]
    S["Staff"] --> D
    D --> CR

    subgraph GCP["Google Cloud (project hivaladvisors-com)"]
        CR["Cloud Run: hivaladvisors<br/>Django + Gunicorn<br/>WhiteNoise serves /static/"]
        GCS[("Cloud Storage<br/>hivaladvisors-com-media<br/>PDFs + previews (public-read)")]
    end

    NEON[("Neon PostgreSQL<br/>Insights metadata, admin users")]

    CR --> NEON
    CR -- "upload / read" --> GCS
    V -. "PDF and preview images<br/>straight from storage.googleapis.com" .-> GCS
```

| Component | Role |
|---|---|
| **Django app** (`app/`) | Views, the `PDFBlog` model, the admin |
| **WhiteNoise** | Serves CSS, JS and images from `static_root/` inside the container, so no separate CDN is needed |
| **Cloud Storage** | Holds uploaded PDFs and generated previews. Visitors load them directly from Google's storage URLs. |
| **Neon** | PostgreSQL: Insight records, admin users, sessions |
| **Cloud Run** | Runs the container; scales up with traffic and down to zero |

---

## 4. Key flows

### 4.1 Publishing an Insight

```mermaid
sequenceDiagram
    actor S as Staff
    participant A as Django admin
    participant M as PDFBlog.save()
    participant G as Cloud Storage
    participant P as pdf2image + Poppler
    participant DB as Neon
    S->>A: Add PDF blog (title, author, PDF)
    A->>M: save()
    M->>G: Upload PDF to blog_pdfs/
    M->>DB: Insert row
    M->>G: Read the PDF back
    M->>P: Render page 1 as JPEG
    M->>G: Upload preview to blog_previews/
    M->>DB: Update preview_image
    Note over M: If preview generation fails, the error is printed<br/>and the Insight is saved without a preview
```

### 4.2 Viewing Insights

```mermaid
sequenceDiagram
    actor V as Visitor
    participant C as Cloud Run (Django)
    participant DB as Neon
    participant G as Cloud Storage
    V->>C: GET /insights?page=2
    C->>DB: Newest PDFBlog rows, 5 per page
    C-->>V: HTML list with preview image URLs
    V->>G: Load preview images and PDFs directly
```

---

## 5. Data model

One model, `app.PDFBlog`:

| Field | Type | Notes |
|---|---|---|
| `title` | CharField (200) | |
| `pdf_file` | FileField | Stored under `blog_pdfs/` |
| `preview_image` | ImageField, optional | Generated automatically under `blog_previews/` |
| `content` | TextField, optional | Searchable text, entered in the admin |
| `author` | CharField (200) | |
| `created_at` | DateTimeField | Set automatically |

Admin users and sessions use Django's built-in tables.

---

## 6. Code structure

```
hivaladvisors.com/
├── hivaladvisors/          Django project: settings.py (reads .env), urls.py, wsgi.py
├── app/                    The site: models.py (PDFBlog), views.py, urls.py, admin.py, migrations/
├── templates/              Page templates (base.html + one per page)
├── static_root/            Static files served by WhiteNoise (template assets, admin CSS/JS)
│   └── assets/             css/, js/, img/, vendor/ (Bootstrap, AOS, Swiper, …)
├── docs/MANUAL.md          This manual
├── Dockerfile              python:3.12-slim + Poppler, runs Gunicorn
├── deploy.sh               Cloud Build + Cloud Run deploy, passing .env as env vars
├── requirements.txt        Pinned Python dependencies
├── .env.example            Every setting, with placeholders
├── manage.py
└── Readme.txt              BootstrapMade template credits and licence link
```

`static_root/` is committed and served as is. There's no `STATICFILES_DIRS`, so edit theme files directly in `static_root/assets/`.

---

## 7. Configuration

All settings come from environment variables. Locally they're read from **`.env`**, which is git-ignored and never copied into the Docker image. On Cloud Run they're set by `deploy.sh`. See [`.env.example`](../.env.example).

| Variable | Required | Default | Purpose |
|---|---|---|---|
| `SECRET_KEY` | **Yes** (when `DEBUG` is off) | A local dev key when `DEBUG=True` | Django secret key. The app refuses to start without it in production. |
| `DEBUG` | No | `False` | `True` for local development |
| `ALLOWED_HOSTS` | No | `*` | Comma-separated host names |
| `DATABASE_URL` | Production | — (uses SQLite) | Neon connection string, e.g. `postgresql://user:pass@host/db?sslmode=require&channel_binding=require` |
| `GS_BUCKET_NAME` | Production | — (uses `./media`) | Cloud Storage bucket for uploads |
| `CSRF_TRUSTED_ORIGINS` | Production | — | Comma-separated HTTPS origins allowed to submit forms, including the admin login |

Production values: `GS_BUCKET_NAME=hivaladvisors-com-media`, and `CSRF_TRUSTED_ORIGINS` listing `hivaladvisors.com`, `www.hivaladvisors.com` and the two Cloud Run URLs.

---

## 8. Running locally

```bash
cd hivaladvisors.com
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
sudo apt-get install -y poppler-utils     # for PDF previews (macOS: brew install poppler)

cp .env.example .env                      # DEBUG=True → SQLite + local media folder
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver                # http://localhost:8000, admin at /admin/
```

To work against the production database or bucket, set `DATABASE_URL` or `GS_BUCKET_NAME` in `.env`. Be careful: changes then affect the live site.

---

## 9. Deployment

Deploys are manual, with `./deploy.sh`:

```mermaid
flowchart LR
    A["./deploy.sh"] --> B{".env present?<br/>SECRET_KEY + DATABASE_URL set?"}
    B -- No --> X([Stop with an error])
    B -- Yes --> C["Convert .env to a<br/>temporary env-vars file"]
    C --> D["gcloud builds submit<br/>Cloud Build builds the Dockerfile"]
    D --> E[("Artifact Registry<br/>cloud-run-source-deploy/hivaladvisors:&lt;timestamp&gt;")]
    E --> F["gcloud run deploy hivaladvisors<br/>--env-vars-file"]
    F --> G([New revision live on hivaladvisors.com])
```

**Requirements:**
- The `gcloud` CLI, with a configuration named **`hivaladvisors`** that's signed in to an account with access to project `hivaladvisors-com`. `deploy.sh` selects it with `CLOUDSDK_ACTIVE_CONFIG_NAME`.
- A filled-in `.env`.

**What `deploy.sh` does:**
1. Checks that `.env` exists and has `SECRET_KEY` and `DATABASE_URL`.
2. Converts `.env` into a temporary Cloud Run env-vars file, deleted afterwards.
3. Builds the image remotely with **Cloud Build** and pushes it to Artifact Registry, tagged with a timestamp.
4. Deploys it to Cloud Run with those environment variables.

**Database migrations aren't run automatically.** After changing models, run `python manage.py migrate` against production, with `DATABASE_URL` in `.env`, before or right after deploying.

---

## 10. Cloud architecture and cost

> **The site runs inside Google Cloud's and Neon's free tiers: about $0 a month for infrastructure.** The only regular cost is the yearly domain registration.

### 10.1 Cloud architecture

```mermaid
flowchart TB
    subgraph NET["Internet"]
        V["Visitors"]
        ST["Staff (admin)"]
        DEV["Developer laptop<br/>./deploy.sh + .env"]
    end

    GD["GoDaddy DNS<br/>hivaladvisors.com → Google"]

    subgraph GCP["Google Cloud · project hivaladvisors-com · us-central1"]
        DM["Cloud Run domain mapping<br/>managed HTTPS certificate"]
        subgraph RUN["Cloud Run (scale to zero)"]
            SVC["Service: hivaladvisors<br/>1 vCPU · 512 MiB · max 2 instances<br/>service account hival-run"]
        end
        CB["Cloud Build<br/>builds the Dockerfile"]
        AR[("Artifact Registry<br/>cloud-run-source-deploy<br/>cleanup: keep 2 latest")]
        GCS[("Cloud Storage bucket<br/>hivaladvisors-com-media<br/>us-central1 · uniform access · public-read")]
    end

    NEON[("Neon PostgreSQL<br/>us-east-2 · serverless")]

    V & ST --> GD --> DM --> SVC
    SVC --> NEON
    SVC <--> GCS
    V -. "PDFs / previews" .-> GCS
    DEV -- "gcloud builds submit" --> CB --> AR -- "image" --> SVC
    DEV -- "gcloud run deploy<br/>(env vars from .env)" --> SVC
```

### 10.2 Monthly cost

| Component | Service and setting | Free allowance (Dec 2026) | Usage | Cost |
|---|---|---|---|---|
| Web server | Cloud Run, request-based, 1 vCPU / 512 MiB, **max 2 instances**, no minimum | 2M requests, 180,000 vCPU-s, 360,000 GiB-s, 1 GiB egress (North America) a month, per billing account | A small marketing site | **$0** |
| HTTPS and custom domain | Cloud Run domain mapping | Included | 1 domain | **$0** |
| Image builds | Cloud Build | 2,500 build-minutes a month | A few minutes per deploy | **$0** |
| Container images | Artifact Registry, keep-2 cleanup | 0.5 GB storage | ≈ 0.16 GB | **$0** |
| Uploaded PDFs | Cloud Storage, us-central1 | 5 GB-months in us-east1, us-west1 or us-central1 | Currently empty | **$0** |
| Database | Neon (Free plan) | 100 CU-hours and 1 GB storage per project; scale to zero after 5 min | A handful of rows | **$0** |
| Static files | WhiteNoise in the container | — | No CDN needed | **$0** |
| DNS | GoDaddy (registrar) | — | — | With the domain |
| Domain | `hivaladvisors.com` | — | — | Yearly |
| **Total infrastructure** | | | | **≈ $0 a month** |

### 10.3 Why it's cost-effective

| Design choice | Effect |
|---|---|
| **Cloud Run with no minimum instances** | Nothing runs, and nothing is billed, between visits |
| **Max 2 instances** | Puts a hard ceiling on cost during traffic spikes or bot traffic |
| **WhiteNoise for static files** | CSS, JS and images come from the same container: no CDN or extra bucket |
| **PDFs served straight from Cloud Storage** | Large files don't use Cloud Run CPU time; the bucket is in a free-tier region |
| **Neon serverless Postgres** | Suspends when idle; no fixed-price database server |
| **Cloud Build instead of local Docker** | Builds don't need Docker on your machine; they fit in the free build minutes |
| **Artifact Registry cleanup (keep 2)** | Old images are deleted automatically, staying under the free 0.5 GB |
| **Secrets in environment variables** | No paid Secret Manager needed |

### 10.4 Compared with alternatives

| Option | Monthly cost | Notes |
|---|---|---|
| **Cloud Run + Cloud Storage + Neon (this)** | **≈ $0** | Scales to zero, managed HTTPS, nothing to patch |
| Shared PHP/WordPress hosting | About $3–10 | Fixed fee; different stack |
| Small VPS (app + Postgres) | About $5–20 | Always on; you manage the OS, TLS, backups and updates |
| VM + Cloud SQL | $10+ for the database alone | A fixed-size database runs even when idle |

### 10.5 If traffic grows

| Limit | What happens | Cost |
|---|---|---|
| Cloud Run free tier | Pay per use automatically, still only while handling requests | Grows with traffic |
| Max 2 instances | Requests queue at the limit; raise `--max-instances` if needed | Higher ceiling |
| Neon Free | Neon Launch (pay as you go, no minimum) | $0.106 per CU-hour, $0.35 per GB-month |
| Cloud Storage over 5 GB | Standard storage pricing | A few cents per GB a month |

**Keep it free:** set a budget alert in GCP (Billing → Budgets & alerts, e.g. $1 a month), confirm the Neon project is on the Free plan, and don't set minimum instances above 0.

*Free allowances and prices are from Google Cloud's and Neon's pricing pages as of December 2026. Google's free tier is per billing account, shared by every project on it.*

---

## 11. Operations

| Task | How |
|---|---|
| Publish an Insight | `/admin/` → **PDF blogs** → **Add**: title, author, PDF. The preview is generated on save. |
| Replace a preview | Clear `preview_image` and save again, or upload an image manually |
| Edit team members | `team()` in `app/views.py` (the list is in code), then deploy |
| Edit page content | The matching file in `templates/`, then deploy |
| Change theme CSS, JS or images | Files in `static_root/assets/`, then deploy |
| Create an admin user | With production `DATABASE_URL` in `.env`: `python manage.py createsuperuser` |
| Deploy | `./deploy.sh` |
| Logs | `gcloud run services logs read hivaladvisors --project hivaladvisors-com --region us-central1 --limit 100` |
| Roll back | Artifact Registry keeps the **2 latest** images: `gcloud run services update-traffic hivaladvisors --to-revisions=<previous-revision>=100 --project hivaladvisors-com --region us-central1`. For anything older, `git revert` and redeploy. |
| Rotate a secret | Update `.env`, then `./deploy.sh` (changing `SECRET_KEY` signs admins out) |

---

## 12. Security

| Topic | Status |
|---|---|
| Secrets | In `.env` (git-ignored, excluded from the image) and in Cloud Run environment variables. None in code. |
| Database | TLS required (`sslmode=require`, `channel_binding=require`) |
| Admin | Django admin login at `/admin/`, with CSRF protection and trusted origins |
| Uploads | The bucket is public-read, so anyone with a file's URL can download it. Only upload PDFs meant to be public. |
| HTTPS | Managed certificate on the Cloud Run domain mapping |
| Repository history | Started fresh when the repository was made public, so no earlier credentials or database files are in it. CI runs with test settings only and needs no secrets. |

---

## 13. Known issues and to-dos

| Issue | Impact | Suggested fix |
|---|---|---|
| Unused templates from the theme: `index.html`, `blog.html`, `blog-details.html`, `portfolio-details.html`, `service-details.html`, `starter-page.html`, `insights.html` | Clutter only; some still reference the removed PHP contact form and its script | Delete them once confirmed unused |
| `ALLOWED_HOSTS=*` | Accepts any Host header | Set it to the real host names in `.env` |
| `X_FRAME_OPTIONS = "ALLOWALL"` | The site can be embedded in other sites' frames (clickjacking risk) | Use `SAMEORIGIN` unless embedding is needed |
| PDF preview errors are only `print()`ed | Failures are easy to miss | Log them properly |
| `/insights` search | `content` is only searchable in the admin | Add public search if useful |
| No automated tests (`app/tests.py` is empty) | Regressions aren't caught | Add basic page and admin tests |

**Template:** the design is BootstrapMade's "Impact" template; see `Readme.txt` for credits and its licence.

---

## 14. Tech stack and versions

Pinned in `requirements.txt`:

| Package | Version | Role |
|---|---|---|
| Python | 3.12 (`python:3.12-slim`) | Runtime |
| Django | 5.1.7 | Web framework |
| gunicorn | 23.0.0 | Production server |
| whitenoise | 6.9.0 | Static files |
| psycopg[binary] | 3.3.9 | PostgreSQL driver |
| django-storages[google] | 1.14.6 | Google Cloud Storage backend |
| pdf2image | 1.17.0 | PDF to image (needs Poppler, installed in the Dockerfile) |
| pillow | 11.3.0 | Image handling |
| asgiref, sqlparse, typing_extensions | 3.8.1, 0.5.3, 4.12.2 | Django dependencies |

Front end: Bootstrap 5 and the template's vendor libraries (AOS, Swiper, GLightbox, Isotope and others) in `static_root/assets/vendor/`.
