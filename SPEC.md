# SPEC.md: Customer Support Desk Backend

Last updated: 28 December 2026

## 1. Intent

This is my capstone and portfolio project. It must demonstrate that I understand backend fundamentals: I can build a feature, debug a failure and explain why each piece exists. I'm learning as I build (no prior tech experience, goal: Forward Deployed / applied AI engineer). Code I can't explain is a failure, even if it works.

## 2. Rules for the coding agent

1. **Don't write or change code unless I ask.** Reading, running checks and explaining are always fine.
2. **Never build ahead.** Only work on the current milestone (section 8).
3. **Design first.** Before code, state the behavior in plain language (actor, action, rule) and wait for my agreement.
4. **Teach the shape, not syntax memorization.** Introduce any new concept in one line before using it. Be concise.
5. **Small changes.** Name the files you will touch, then explain what each change does and how it can fail.
6. **Verify by running.** Never claim something works without running it. Say what you could not check.
7. **Don't invent.** If this file doesn't decide something (a column, a rule, a route), ask me.
8. **Protect data and secrets.** Never print or commit `.env`. Never edit an applied migration, drop or reset a database, delete files, commit or push without my approval.

## 3. First task: audit this repo

1. Compare the repo with sections 6 and 7. Read only.
2. Report each item as **OK**, **Differs** or **Missing**, with one line of evidence.
3. Run the checks that are safe to run (the app starts, the requests in section 7 behave as listed, `alembic current` and `alembic heads` agree).
4. Propose the smallest list of changes that brings the repo to the current state. **Wait for my go-ahead**, then make only those.

The database files were written by me and are described here only in outline. Keep any working version you find. If one is missing, tell me so I can copy it from my old `labbin` folder. Don't recreate it from guesswork.

## 4. Product

A customer support desk. One support company serves customer organizations.

| Actor | Action | Rule |
| --- | --- | --- |
| Customer | opens a ticket | belongs to one organization; a new ticket is open |
| Customer | views tickets | only their own organization's |
| Agent | investigates, changes status | `open` → `in_progress` → `resolved` |
| Customer or agent | comments on a ticket | only on tickets they can see |
| Admin | manages roles | admin only |

Out of version 1: company settings.

### Data model

- `organizations`, `users`, `tickets`, `comments`.
- One `users` table with a `role` column: `customer`, `agent`, `admin`. Only customers have an `organization_id`, and a customer must have one (enforced in application code).
- `tickets`: `created_by` and optional `assigned_to` point at `users`.
- `status` is `open`, `in_progress` or `resolved`, enforced by a CHECK constraint.
- `created_at` is filled by the database.
- `relationship()` is added only when a route needs it.

### Open questions (ask me when they matter)

- Is the one-step status rule final (no skipping or reopening)? It is in the code as a proposal.
- Another organization's ticket: reply 403 or 404? (404 recommended, so its existence stays hidden.)
- Can tickets be deleted? The current DELETE route is practice only.
- Who can assign a ticket?

## 5. Stack

Python 3.12, FastAPI, Uvicorn, Pydantic (and pydantic-settings), PostgreSQL (local, under WSL Ubuntu), SQLAlchemy, Alembic, virtual environment `.venv`. Later: password hashing, JWT, pytest, HTTPX, asyncio, Docker.

## 6. Current files

| File | Expected content |
| --- | --- |
| `.env` | `DATABASE_URL` (later `SECRET_KEY`); ignored by Git |
| `.gitignore` | ignores at least `.env` and `.venv` |
| `alembic.ini`, `migrations/` | 3 applied migrations on the "library" database: create tables, add `year`, add `isbn` |
| `app/config.py` | `Settings` via pydantic-settings |
| `app/database.py` | engine and `Base` |
| `app/models.py` | practice tables `Author`, `Book`, `Member`, `Loan`; `Book.year` optional, `Book.isbn` has `server_default="unknown"` |
| `app/support_models.py` | `Organization`, `User`, `Ticket`, `Comment` as in section 4; **not migrated yet** |
| `app/main.py` | ticket routes, below |
| `check_models.py`, `check_support.py` | print the SQL the models stand for |
| `try_sessions.py` | Session create, read, update, delete demo on the library tables |

`http_demo.py` is a throwaway practice server and doesn't belong in this repo. The library tables are practice only; ask me before removing them.

## 7. Current API

Tickets are held in memory and vanish on restart. The routes are not connected to PostgreSQL yet, and there is no authentication. `internal_note` exists only to show that the output schema hides private fields.

Run from the project root: `uvicorn app.main:app --reload`

| Request (fresh start) | Expected |
| --- | --- |
| `GET /tickets/1` | 200, no `internal_note` |
| `GET /tickets/99` | 404 |
| `POST /tickets` with a 3 to 100 character title | 201, status `open` |
| `POST /tickets` with `{"title": "Hi"}` | 422 |
| `PATCH /tickets/1` with `{"status": "resolved"}` | 409 |
| `PATCH /tickets/1` with `{"status": "in_progress"}` | 200 |
| `PATCH /tickets/1` with `{"status": "banana"}` | 422 |
| `DELETE /tickets/1` | 204 |

Reference `app/main.py`:

```python
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

tickets = {
    1: {"id": 1, "title": "Cannot log in", "status": "open", "internal_note": "VIP customer"}
}

Status = Literal["open", "in_progress", "resolved"]


class TicketCreate(BaseModel):  # input for POST
    title: str = Field(min_length=3, max_length=100)


class TicketUpdate(BaseModel):  # input for PATCH
    status: Status


class TicketOut(BaseModel):  # output: only these fields leave the server
    id: int
    title: str
    status: Status


NEXT_STATUS = {"open": "in_progress", "in_progress": "resolved"}


def find_ticket(ticket_id: int):
    if ticket_id not in tickets:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return tickets[ticket_id]


@app.get("/tickets/{ticket_id}", response_model=TicketOut)
def get_ticket(ticket_id: int):
    return find_ticket(ticket_id)


@app.post("/tickets", status_code=201, response_model=TicketOut)
def create_ticket(data: TicketCreate):
    new_id = max(tickets, default=0) + 1
    tickets[new_id] = {"id": new_id, "title": data.title, "status": "open"}
    return tickets[new_id]


@app.patch("/tickets/{ticket_id}", response_model=TicketOut)
def update_ticket(ticket_id: int, data: TicketUpdate):
    ticket = find_ticket(ticket_id)
    if data.status != NEXT_STATUS.get(ticket["status"]):
        message = f"Cannot move from {ticket['status']} to {data.status}"
        raise HTTPException(status_code=409, detail=message)
    ticket["status"] = data.status
    return ticket


@app.delete("/tickets/{ticket_id}", status_code=204)
def delete_ticket(ticket_id: int):
    find_ticket(ticket_id)
    del tickets[ticket_id]
```

## 8. Roadmap

Done: databases (design, models, migrations, Session CRUD, SQL); HTTP basics, FastAPI routes, Pydantic validation, error handling.

| Order | Milestone | Done when |
| --- | --- | --- |
| **1 (current)** | Database session per request (`Depends(get_db)`) | routes use a Session that is closed after each request |
| 2 | Full request flow | support tables migrated; tickets survive a restart |
| 3 | Tests | pytest with a separate test database |
| 4 | Authentication and roles | hashed passwords, JWT login, protected routes |
| 5 | Access control tests | one organization cannot reach another's data |
| 6 | Async | I can explain blocking vs non-blocking and `gather` |
| 7 | Deploy and observe | runs in Docker, deployed, with logging |

Git throughout: one commit per feature with a clear message.

Can wait: services layer, extra failure-case tests, async SQLAlchemy, health check, branches and merge, deeper type hints and exceptions.

Market tools, introduced as concepts at the matching step: CI/CD (after tests), Redis (after the request flow), cloud hosting (deploy), Kubernetes (much later). Don't add any without asking.

## 9. Portfolio definition of done

- A new person can set it up and run it from the README.
- The README explains what it does and why the main design decisions were made.
- Tests pass, including the access control tests.
- No secrets in the code or Git history.
- Dependencies are listed in a file.
- It runs in Docker and is deployed.
- I can explain every part of it.

## 10. Keeping this file true

When a milestone is finished or a decision is made, propose the edit to this file and let me approve it.
