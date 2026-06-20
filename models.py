from sqlalchemy import Column, Integer, String, Date
from database import Base
from pydantic import BaseModel, Field
from datetime import date
from typing import Optional

# SQLAlchemy Model
class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    category = Column(String, index=True)
    goal_count = Column(Integer, default=1)
    current_progress = Column(Integer, default=0)
    streak = Column(Integer, default=0)
    last_practiced = Column(Date, nullable=True)

# Pydantic Models for API
class SkillBase(BaseModel):
    name: str
    category: str
    goal_count: int = Field(gt=0)

class SkillCreate(SkillBase):
    pass

class SkillUpdate(SkillBase):
    pass

class SkillResponse(SkillBase):
    id: int
    current_progress: int
    streak: int
    last_practiced: Optional[date] = None

    class Config:
        from_attributes = True
