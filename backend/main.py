from dotenv import load_dotenv
from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

import models
import schemas
from agent import run_agent
from database import Base, SessionLocal, engine

load_dotenv()

Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI-First CRM HCP Module")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/")
def root():
    return {"status": "ok", "service": "ai-crm-hcp-module", "docs": "/docs"}


@app.post("/log-interaction")
def log_interaction(data: schemas.InteractionCreate, db: Session = Depends(get_db)):
    interaction = models.HCPInteraction(
        hcp_name=data.hcp_name,
        date=data.date,
        time=data.time,
        interaction_type=data.interaction_type,
        topics=data.topics,
        materials_shared=data.materials_shared,
        interest=data.interest,
        outcome=data.outcome,
        notes=data.notes,
    )

    db.add(interaction)
    db.commit()
    db.refresh(interaction)

    return {"message": "Interaction logged successfully", "id": interaction.id}


@app.post("/chat")
def chat(payload: schemas.ChatRequest):
    reply = run_agent(payload.message)
    return {"reply": reply}