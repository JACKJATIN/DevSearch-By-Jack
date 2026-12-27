<div align="center">
  <a href="https://devsearch-by-jack.onrender.com/">
    <img src="https://readme-typing-svg.herokuapp.com?font=Fira+Code&weight=600&size=30&pause=1100&color=77E6F7&center=true&vCenter=true&width=760&height=74&lines=DEVSEARCH;Find+your+people.+Showcase+your+work.;Build+in+public.+Grow+together." alt="DevSearch — Find your people. Showcase your work. Build in public. Grow together." />
  </a>

  <p><strong>A developer discovery platform for profiles, projects, skills, and community feedback.</strong></p>

  <p>
    <a href="https://devsearch-by-jack.onrender.com/"><img src="https://img.shields.io/badge/Live%20demo-Open%20DevSearch-41bdd0?style=for-the-badge&logo=render&logoColor=white" alt="Open the live DevSearch demo" /></a>
    <a href="https://github.com/JACKJATIN/DevSearch-By-Jack"><img src="https://img.shields.io/badge/Source-GitHub-171a2b?style=for-the-badge&logo=github&logoColor=white" alt="DevSearch source on GitHub" /></a>
  </p>

  <p>
    <img src="https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.11 and 3.12" />
    <img src="https://img.shields.io/badge/Django-5.0-0C4B33?style=flat-square&logo=django&logoColor=white" alt="Django 5" />
    <img src="https://img.shields.io/badge/DRF-REST%20API-C03A2B?style=flat-square" alt="Django REST Framework" />
    <img src="https://img.shields.io/badge/PostgreSQL-Neon-4169E1?style=flat-square&logo=postgresql&logoColor=white" alt="PostgreSQL on Neon" />
    <img src="https://img.shields.io/badge/Hosting-Render-5B5BD6?style=flat-square&logo=render&logoColor=white" alt="Hosted on Render" />
  </p>
</div>

---

## Project overview

DevSearch helps developers make their work discoverable. Members can create a public profile, describe their skills, publish projects with source and demo links, and get feedback through project reviews and votes. Visitors can search profiles and projects; signed-in members can manage their account and use the inbox.

The application is a server-rendered Django site with a focused REST API. Django templates and lightweight JavaScript power the browser experience. PostgreSQL stores application data, Neon Object Storage stores uploaded media through its S3-compatible API, and Render hosts the web service.

**Live demo:** [devsearch-by-jack.onrender.com](https://devsearch-by-jack.onrender.com/)<br />
**Source:** [JACKJATIN/DevSearch-By-Jack](https://github.com/JACKJATIN/DevSearch-By-Jack)

## Product tour

| Area | What it does |
| --- | --- |
| Developer directory | Search and browse public developer profiles. |
| Profiles and skills | Show a bio, location, social links, profile image, and skills with descriptions. |
| Project discovery | Browse, search, and paginate project cards; open a detail page with its description, links, tags, and feedback. |
| Project management | Signed-in developers can create, edit, and delete their projects from the web interface. |
| Feedback | Members can leave an up or down review. Project totals and positive-feedback ratio are calculated from reviews. |
| Messaging | Send a message to a developer and manage received messages in the inbox. |
| Account tools | Register, sign in, edit profile details, manage skills, and use password-reset pages. |
| REST API | Read projects, obtain and refresh JWTs, vote on a project, and remove a tag from a project you own. |

## Architecture

```mermaid
flowchart LR
    V[Visitor or developer browser] -->|HTML forms and pages| R[Render web service]
    C[API client] -->|JSON and JWT| R
    R --> W[Django application<br/>Waitress WSGI server]
    W -->|profiles, skills, projects,<br/>tags, reviews, messages| DB[(Neon PostgreSQL)]
    W -->|S3-compatible media API| OBJ[(Neon Object Storage)]
    W -->|manifest static assets| WH[WhiteNoise]
    WH --> V
    OBJ -->|public media URLs| V
```

### Request and data flow

1. Django routes browser requests to the `users` or `projects` app and renders templates.
2. The REST API returns project data as JSON. JWT authentication protects voting and tag removal.
3. The Django ORM reads and writes relational data in PostgreSQL.
4. Django Storage, through `django-storages`, sends media operations to Neon Object Storage using S3-compatible credentials.
5. WhiteNoise serves collected, fingerprinted static files from the Render web service.

## Technology

| Layer | Technologies |
| --- | --- |
| Browser UI | Django templates, HTML, CSS, JavaScript, UIkit components |
| Application | Python, Django, Django forms, Django signals |
| API and auth | Django REST Framework, Simple JWT |
| Relational data | PostgreSQL on Neon |
| Uploaded media | Neon Object Storage, S3-compatible API, `django-storages`, boto3 |
| Static assets | WhiteNoise, Django `collectstatic` |
| Web server | Waitress WSGI server |
| Hosting and deploy | Render web service, Git-based deploys |

## Data model

```mermaid
erDiagram
    USER ||--|| PROFILE : has
    PROFILE ||--o{ SKILL : lists
    PROFILE ||--o{ PROJECT : owns
    PROJECT }o--o{ TAG : categorizes
    PROFILE ||--o{ REVIEW : writes
    PROJECT ||--o{ REVIEW : receives
    PROFILE ||--o{ MESSAGE : sends_or_receives
```

- **Profile** extends Django's user account with public identity, biography, location, social links, and profile media.
- **Skill** belongs to a profile and can include a description.
- **Project** belongs to a profile and stores its description, featured image, source link, demo link, and cached vote summary.
- **Tag** labels projects; the relationship between projects and tags is many-to-many.
- **Review** connects one profile to one project and records an up or down vote plus an optional comment. The database enforces one review per profile and project.
- **Message** stores sender, recipient, subject, body, read state, and creation time.

## REST API

All routes are under `/api/`. Project IDs are UUIDs. The project-detail route currently has no trailing slash; the other listed routes do.

| Method | Path | Access | Purpose |
| --- | --- | --- | --- |
| `GET` | `/api/` | Public | List API routes. |
| `GET` | `/api/projects/` | Public | Return projects as serialized JSON. |
| `GET` | `/api/projects/<id>` | Public | Return one project, including owner, tags, and reviews. |
| `POST` | `/api/users/token/` | Credentials in request body | Obtain access and refresh JWTs. |
| `POST` | `/api/users/token/refresh/` | Refresh JWT | Obtain a new access token. |
| `POST` | `/api/projects/<id>/vote/` | Access JWT | Submit or update the signed-in profile's up/down vote. |
| `DELETE` | `/api/remove-tag/` | Access JWT; project owner | Remove a tag association. JSON body: `{"project":"<project UUID>","tag":"<tag UUID>"}`. |

The API uses the `Authorization: Bearer <access-token>` header for protected requests. The configured access-token lifetime is one day and the refresh-token lifetime is 30 days.

### Example: read the project list

```bash
curl -sS https://devsearch-by-jack.onrender.com/api/projects/
```

### Example: obtain a token

```bash
curl -sS -X POST https://devsearch-by-jack.onrender.com/api/users/token/ \\
  -H 'Content-Type: application/json' \
  -d '{"username":"YOUR_USERNAME","password":"YOUR_PASSWORD"}'
```

Keep tokens and passwords out of shell history, screenshots, logs, and source control when using real accounts.

## Local development

### Requirements

- Python 3.11 or 3.12 (the local development environment is Python 3.12)
- A PostgreSQL database URL
- Neon Object Storage credentials for uploading media
- SMTP credentials if you want registration and password-reset email delivery

### 1. Clone and create a virtual environment

```bash
git clone https://github.com/JACKJATIN/DevSearch-By-Jack.git
cd DevSearch-By-Jack
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On Windows PowerShell, activate the environment with `.venv\Scripts\Activate.ps1`.

### 2. Configure environment variables

The Django settings read environment variables directly; they do not automatically load a `.env` file. Set values in your shell or use a private environment loader. Never commit real credentials.

```bash
export SECRET_KEY='replace-with-a-local-secret'
export DATABASE_URL='postgresql://USER:PASSWORD@HOST/DBNAME?sslmode=require'

# Needed for uploads to Neon Object Storage
export AWS_ACCESS_KEY_ID='your-neon-object-storage-access-key'
export AWS_SECRET_ACCESS_KEY='your-neon-object-storage-secret-key'
export AWS_ENDPOINT_URL_S3='https://your-neon-s3-endpoint'
export AWS_REGION='ap-southeast-1'
export AWS_STORAGE_BUCKET_NAME='devsearch-media'

# Needed for SMTP email delivery
export EMAIL_HOST_USER='your-sender@example.com'
export EMAIL_HOST_PASSWORD='your-smtp-app-password'
```

Use a development database and storage credentials that you control. The configured bucket serves media at public URLs; do not put private documents in it.

### 3. Migrate and run

```bash
python manage.py check
python manage.py migrate
python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/). To create an admin account, run:

```bash
python manage.py createsuperuser
```

### Run the tests

```bash
python manage.py test
```

The Django test suite covers API route responses, project reads, token issue and refresh, anonymous access rejection, vote behavior, and tag-removal ownership checks.

## Deployment

The live demo is deployed as a Render Python web service. Its build script installs requirements, collects static files, and applies database migrations. Waitress starts the WSGI application on Render's assigned `$PORT`.

| Resource | Role |
| --- | --- |
| Render web service | Runs Django and Waitress; serves the public site and API. |
| Neon PostgreSQL | Stores user accounts, profiles, skills, projects, tags, reviews, and messages. |
| Neon Object Storage | Stores uploaded profile and project media through the S3-compatible API. |
| WhiteNoise | Serves versioned static CSS, JavaScript, and bundled images. |

Required deployment variables include `SECRET_KEY` and `DATABASE_URL`. Media uploads also need the `AWS_*` variables above. Email delivery needs `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD`.

## Interview notes

### A concise project walkthrough

> DevSearch is a Django application where developers can publish profiles and projects, find other developers, and give project feedback. It uses Django templates for the web UI, Django REST Framework with Simple JWT for project APIs, Neon PostgreSQL for relational data, and Neon Object Storage for uploaded media. Render runs the app with Waitress, while WhiteNoise serves collected static files.

### Questions this project can help you discuss

**Why use Django?**

Django provides authentication, forms, ORM models, migrations, routing, templates, and an admin interface in one framework. That lets the project keep the browser application and data model close together while exposing selected operations through a REST API.

**How are public pages and API access handled?**

The browser UI uses Django's session-based authentication and login-required views for account management. API reads are public. API voting and tag removal require a Simple JWT access token. Tag removal also checks that the authenticated profile owns the project.

**How are project votes modeled?**

A review belongs to one profile and one project. A unique database constraint prevents the same profile from creating multiple reviews for the same project. The API obtains that review, updates its vote value, and returns the serialized project summary.

**Why separate PostgreSQL and object storage?**

PostgreSQL is suited to relational records and queries across users, projects, reviews, and tags. Images and other uploaded media are stored as objects, with Django Storage handling S3-compatible requests to Neon Object Storage.

**How are static files different from uploaded media?**

Static files are part of the application build and are collected and served by WhiteNoise. Uploaded profile and project media are stored separately in Neon Object Storage.

**How do you test access control?**

Django's test client and DRF's API client verify successful reads, JWT issue and refresh, rejection of anonymous writes, and owner-only tag removal. The tests use isolated temporary database records.

**What would you improve next?**

Useful next steps include API pagination and filtering, query prefetching for nested serializers, rate limits for public endpoints, a CORS allowlist for known browser clients, and integration tests for media uploads and email delivery. CORS is currently configured to allow all origins, so restricting it would be part of a production-hardening pass.

## Repository layout

```text
DevSearch-By-Jack/
├── DevSearch/       # Django settings, root URLs, WSGI application
├── users/           # Accounts, profiles, skills, messages, and templates
├── projects/        # Projects, tags, reviews, forms, and templates
├── api/             # Project API, JWT routes, serializers, and API tests
├── templates/       # Shared site and password-reset templates
├── static/          # CSS, JavaScript, UI components, and bundled assets
├── scripts/         # Maintenance utilities
├── build.sh         # Render build steps
├── manage.py        # Django management entry point
└── requirements.txt # Pinned Python dependencies
```

## Contributing

1. Create a feature branch from `main`.
2. Keep secrets and local environment files out of commits.
3. Run `python manage.py check` and `python manage.py test`.
4. Open a pull request with a concise summary and test results.

---

<div align="center">
  <strong>Discover people. Share what you build. Make the next connection.</strong><br />
  <a href="https://devsearch-by-jack.onrender.com/">Explore the live demo</a>
</div>
