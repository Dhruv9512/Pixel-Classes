# Pixel Classes

**Course material, question papers, answers, and conversations in one Django API.**

Pixel Classes combines an academic resource catalog with account, community, and real-time messaging features. The API manages courses, subjects, question and answer PDFs, profiles, follows, and direct messages.

## Features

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

The root router includes `/api/user/`, `/api/home/`, `/api/Profile/`, `/api/chatting/`, `/api/core/`, `/api/me/`, and `/api/ws-token/`. Selected endpoints:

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

Authentication and request payloads are defined in the corresponding views and serializers.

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
    Follow }o--o{ Follow : follows
```

## Stack and setup

Dependencies include Django, Django REST Framework, Simple JWT, Channels, Daphne, Celery with Redis, PostgreSQL and MySQL drivers, Google authentication libraries, and Vercel Blob. `render.yml` declares a Render Docker web service. `requirements.txt` is unpinned, so test package versions together before deploying.

With a compatible Python interpreter:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py check
```

Copy `.env.example` to an ignored `.env`, then set up an isolated local database and development Redis service before starting workers or applying migrations. Use development values and never commit real credentials. Provider variables are needed only for features that use those services.

## Deployment and limitations

The repository declares a Render Docker service. Its current Channels setting uses `InMemoryChannelLayer`, which confines messages to one process; a shared channel backend is needed for multi-process or multi-instance delivery. Debug output and generated Python files are excluded from the current source tree. A working public demo URL and genuine screenshots still need verification.
