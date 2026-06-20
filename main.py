from fastapi import FastAPI, Depends, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import List
from datetime import date, timedelta

from database import engine, get_db, Base
import models

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Skill Tracker API")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
def read_root(request: Request, db: Session = Depends(get_db)):
    skills = db.query(models.Skill).all()
    total_skills = len(skills)
    total_practices = sum(s.current_progress for s in skills)
    highest_streak = max([s.streak for s in skills], default=0)
    
    return templates.TemplateResponse(
        "index.html", 
        {
            "request": request, 
            "skills": skills,
            "total_skills": total_skills,
            "total_practices": total_practices,
            "highest_streak": highest_streak
        }
    )

@app.post("/api/skills", response_model=models.SkillResponse)
def create_skill(skill: models.SkillCreate, db: Session = Depends(get_db)):
    db_skill = models.Skill(**skill.model_dump())
    db.add(db_skill)
    db.commit()
    db.refresh(db_skill)
    return db_skill

@app.put("/api/skills/{skill_id}", response_model=models.SkillResponse)
def update_skill(skill_id: int, skill: models.SkillUpdate, db: Session = Depends(get_db)):
    db_skill = db.query(models.Skill).filter(models.Skill.id == skill_id).first()
    if db_skill is None:
        raise HTTPException(status_code=404, detail="Skill not found")
    
    update_data = skill.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_skill, key, value)
        
    db.commit()
    db.refresh(db_skill)
    return db_skill

@app.post("/api/skills/{skill_id}/practice")
def practice_skill(skill_id: int, db: Session = Depends(get_db)):
    db_skill = db.query(models.Skill).filter(models.Skill.id == skill_id).first()
    if db_skill is None:
        raise HTTPException(status_code=404, detail="Skill not found")
    
    today = date.today()
    
    last_practiced_date = db_skill.last_practiced
    if hasattr(last_practiced_date, 'date'):
        last_practiced_date = last_practiced_date.date()
    elif isinstance(last_practiced_date, str):
        try:
            last_practiced_date = date.fromisoformat(last_practiced_date.split('T')[0][:10])
        except ValueError:
            last_practiced_date = None
            
    if last_practiced_date == today:
        raise HTTPException(status_code=400, detail="Already logged for today")
    
    # Check streak
    if last_practiced_date == today - timedelta(days=1):
        db_skill.streak += 1
    else:
        db_skill.streak = 1
        
    db_skill.current_progress += 1
    db_skill.last_practiced = today
        
    db.commit()
    return {"ok": True}

@app.delete("/api/skills/{skill_id}")
def delete_skill(skill_id: int, db: Session = Depends(get_db)):
    db_skill = db.query(models.Skill).filter(models.Skill.id == skill_id).first()
    if db_skill is None:
        raise HTTPException(status_code=404, detail="Skill not found")
    
    db.delete(db_skill)
    db.commit()
    return {"ok": True}
