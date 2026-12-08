from fastapi import FastAPI
from pydantic import BaseModel, StringConstraints
from typing import Annotated
from router import VERSION, load_router

app = FastAPI(title="Telecom Ticket Router", version=VERSION)
router = load_router()


class Ticket(BaseModel):
    text: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=2000)]


@app.post("/route")
def route(ticket: Ticket):
    return router.route(ticket.text)


@app.get("/health")
def health():
    return {"status": "ready", "model_version": VERSION, "indexed_examples": len(router.owners)}
