from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

tickets = {
    1: {"id": 1, "title": "Cannot log in", "status": "open", "internal_note": "VIP customer"}
}

Status = Literal["open", "in_progress", "resolved"]


class TicketCreate(BaseModel):
    title: str = Field(min_length=3, max_length=100)


class TicketUpdate(BaseModel):
    status: Status


class TicketOut(BaseModel):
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