from datetime import date, time

from pydantic import BaseModel


class InteractionCreate(BaseModel):
    hcp_name: str
    date: date
    time: time
    interaction_type: str
    topics: str
    materials_shared: str
    interest: str
    outcome: str
    notes: str


class ChatRequest(BaseModel):
    message: str