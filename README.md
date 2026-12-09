# Pixel Classes

**A Django backend for sharing course material, question papers, answers, and conversations.**

Pixel Classes combines an academic resource catalog with social and real-time features. Its API manages courses, subjects, question PDFs, answer PDFs, user accounts, profiles, follows, and direct messages. This repository is the backend; a separate frontend has not been verified.

## What the source implements

| Area | Implementation |
| --- | --- |
| Academic resources | Course and subject models; question PDFs filtered by course, semester, subject, year, and other metadata; answer PDFs linked to questions. |
| Accounts | Registration, login, logout, OTP verification, password reset, and Google login/signup API routes. |
| Community | Profiles and following relationships. |
| Messaging | Message model and Channels routes for chat, message inbox, and notifications. |
| Background work | Celery configuration and task modules; Redis appears in the dependency list. |

## Architecture

```mermaid
flowchart LR
    Client[Client application] -->|HTTP| DRF[Django REST API]
    Client -->|WebSocket| Channels[Django Channels]
    DRF --> Accounts[User and profile apps]
    DRF --> Resources[Course and PDF apps]
    Channels --> Chat[Chat and notification consumers]
    Accounts --> DB[(Relational database)]
    Resources --> DB
    Chat --> DB
    DRF --> Celery[Celery tasks]
```

The `home` app owns courses, subjects, question PDFs, and answers. The `user` app exposes account routes. `Profile` handles user profiles and follows. `chatting` contains messages and WebSocket consumers. `Pixel` holds project settings, ASGI wiring, and root routing.

## API surface

The root router includes `/api/user/`, `/api/home/`, `/api/Profile/`, `/api/chatting/`, `/api/core/`, `/api/me/`, and `/api/ws-token/`. Verified examples from the route files include:

| Method | Route | Purpose |
| --- | --- | --- |
| `POST` | `/api/user/register/` | Registration. |
| `POST` | `/api/user/login/` | Login. |
| `POST` | `/api/user/verify-otp/` | OTP verification. |
| `POST` | `/api/user/google-login/` | Google sign-in. |
| `GET` | `/api/home/courses/` | Course catalog. |
| `GET` | `/api/home/QuePdf/` | Question PDFs. |
| `POST` | `/api/home/AnsPdf/` | Answer PDFs. |
| WebSocket | `ws/chat/` | Chat. |
| WebSocket | `ws/message-inbox/` | Message inbox. |
| WebSocket | `ws/notifications/` | Notifications. |

The URL configuration establishes these paths. Request schemas and permission rules should be read from the views before writing a client.

## Data relationships

```mermaid
erDiagram
    CourseList ||--o{ Subject : contains
    CourseList ||--o{ QuePdf : contains
    QuePdf ||--o{ AnsPdf : has
    User ||--o{ Message : sends
    User ||--o{ Message : receives
    User ||--o{ profile : owns
    User ||--o| Follow : has
```

## Stack and setup

The declared dependencies include Django, Django REST Framework, Simple JWT, Channels, Daphne, Celery with Redis, PostgreSQL and MySQL drivers, Google authentication libraries, and Vercel Blob. `render.yml` declares a Render Docker web service. Dependencies in `requirements.txt` are currently unpinned, so a successful install on a particular Python version still needs verification.

For a compatible Python interpreter, the intended local flow is:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py check
```

Copy `.env.example` to an ignored `.env`, then set up an isolated local database and development Redis service before starting workers or applying migrations. The saved Pixel Classes configuration has external database and broker URLs; it was not copied into the checkout or used for tests. Use development values and never commit real credentials. Exact required versus optional provider variables depend on the feature being exercised.

## Deployment and limitations

The repository declares a Render Docker service. Its current Channels setting uses `InMemoryChannelLayer`, which confines messages to one process; a shared channel backend is needed for multi-process or multi-instance delivery. The repository also contains a tracked debug log and generated files, which should be reviewed before cleanup. No live demo URL is verified for this backend.
