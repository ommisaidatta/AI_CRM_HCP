from sqlalchemy import Column, Integer, String, Date, Time, Text, TIMESTAMP
from sqlalchemy.sql import func
from database import Base


class HCPInteraction(Base):
    __tablename__ = "hcp_interactions"

    id = Column(Integer, primary_key=True, index=True)

    hcp_name = Column(String, nullable=False)
    date = Column(Date, nullable=True)
    time = Column(Time, nullable=True)

    interaction_type = Column(String, nullable=True)
    topics = Column(Text, nullable=True)

    materials_shared = Column(Text, nullable=True)
    interest = Column(String, nullable=True)

    outcome = Column(String, nullable=True)
    notes = Column(Text, nullable=True)

    created_at = Column(TIMESTAMP, server_default=func.now())