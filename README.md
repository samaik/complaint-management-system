# DigiExample Complaint Management System

## Overview

A full-stack Django web application that provides the following features:


- **Complaint & Fault Management**: for customers to submit and track complaints, and for internal agents/admins to manage them through a defined workflow
- **AI Customer Chatbot**: for logged-in customers to ask natural language questions about their account and receive accurate, data-driven responses

---

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) (v24+)
- [Docker Compose](https://docs.docker.com/compose/install/) (v2+)
- A free [Groq API key](https://console.groq.com) (no credit card required)

---

## Environment Setup

Copy `.env.sample` to `.env` and fill in your values:

| Variable | Description |
|---|---|
| `SECRET_KEY` | Django secret key (long random string) |
| `DEBUG` | Debug mode (`True` for dev, `False` for prod) |
| `ALLOWED_HOSTS` | Comma-separated allowed hostnames |
| `POSTGRES_DB` | PostgreSQL database name (used in docker-compose) |
| `POSTGRES_USER` | PostgreSQL username (used in docker-compose) |
| `POSTGRES_PASSWORD` | PostgreSQL password (used in docker-compose) |
| `DATABASE_URL` | A 12-factor URL for the database (used by Django). See [here](https://github.com/jazzband/dj-database-url?tab=readme-ov-file#url-schema) for examples  |
| `GROQ_API_KEY` | Your Groq API key for the AI chatbot |

---

## How to Run

### First run (builds images, runs migrations, seeds data automatically):

```bash
docker compose up -d --build
```

### Subsequent runs:

```bash
docker compose up -d
```

The application will be available on port 8000.

To stop:
```bash
docker compose down
```

To stop and remove all data (fresh start):
```bash
docker compose down -v
```

---

## How to Seed the Database

Every time the container is started, docker will run the following commands:
```bash
python manage.py migrate --noinput
python manage.py seed_data
```

These commands will create the tables needed for the application in the database and seed it with data to use the application.

The `python manage.py seed_data` command will check that data does not already exist in the database before attempting to seed it, ensuring that duplicate data will not be inserted.

---

## Default Login Credentials

All accounts are created by the seed command. Passwords follow the pattern `Role@1234`.

### Admin
| Username | Password |
|---|---|
| `admin1` | `Admin@1234` |

### Agents
| Username | Password | Full Name |
|---|---|---|
| `agent1` | `Agent@1234` | Marcus Bell |
| `agent2` | `Agent@1234` | Sophie Turner |
| `agent3` | `Agent@1234` | James Okafor |

### Customers
| Username | Password | Account Ref | Plan |
|---|---|---|---|
| `customer1` | `Customer@1234` | ACC-10001 | Standard |
| `customer2` | `Customer@1234` | ACC-10002 | Basic |
| `customer3` | `Customer@1234` | ACC-10003 | Premium |
| `customer4` | `Customer@1234` | ACC-10004 | Standard |
| `customer5` | `Customer@1234` | ACC-10005 | Basic |

---

## Chatbot Setup

The AI chatbot requires a valid `GROQ_API_KEY` in `.env`.

1. Sign up at [https://console.groq.com](https://console.groq.com) (free, no credit card)
2. Create an API key in the console
3. Add it to `.env`: `GROQ_API_KEY=gsk_your_key_here`
4. Restart the containers: `docker compose down && docker compose up`

The chatbot uses the `llama-3.1-8b-instant` model. It is only accessible to users with the **customer** role. Log in as any `customer1`–`customer5` and navigate to **AI Assistant** in the sidebar.

The chatbot:
- Fetches real account data from the database on every message
- Passes it as context to the LLM (not stored in prompts permanently)
- Maintains conversation history within the browser session
- Instructs the LLM to answer only from provided context and clearly state when information is unavailable

---

## Application Structure

```
complaint-management-system/
├── mainapp/              # Django project (settings, urls, wsgi)
├── accounts/             # User model, roles, profiles, plans, outages, dashboards
│   └── management/
│       └── commands/
│           └── seed_data.py   # Database seeding command
├── complaints/           # Complaint & note models, workflow views
├── chatbot/              # Groq API integration, context builder, chat views
├── templates/            # All HTML templates
│   ├── base.html
│   ├── accounts/
│   ├── complaints/
│   └── chatbot/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env
```

---

## Assumptions & Design Decisions

- A user may only have one role.
- A customer's profile information and service plan are stored in tables in this database.
- Network outage information is stored in tables in this database.
