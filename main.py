
from fastapi import FastAPI,HTTPException,Query,Depends
from fastapi.middleware.cors import CORSMiddleware
import models
from database import engine, Base, get_db

from sqlalchemy.orm import Session
from pydantic import BaseModel,Field,field_validator
from sqlalchemy import func,or_
import math
from schemas import DeveloperCreate, UserCreate, UserLogin, UserResponse
from auth import router as auth_router
from security import get_current_user, require_admin
from uploads import router as uploads_router
import os

Base.metadata.create_all(bind=engine)

app = FastAPI()
app.include_router(auth_router)
app.include_router(uploads_router)

frontend_url = os.getenv(
    "FRONTEND_URL",
    "http://localhost:4200"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[frontend_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "Hello, Python Backend!"}

@app.get("/skills")
def get_skills():
    return {
        "skills": ["Angular", "Python", "JavaScript"]
    }

@app.get("/greet/{name}")
def greet_user(name: str):
    return {
        "message": f"Hello, {name}! Welcome to Python."
    }


@app.get("/developers")
def get_developers():
    return {"developers": developers_data}


@app.post("/developers")
def add_developer(developer: DeveloperCreate):
    new_developer = {
        "id": max((d["id"] for d in developers_data), default=0) + 1,
        "name": developer.name,
        "skill": developer.skill,
        "experience": developer.experience
    }

    developers_data.append(new_developer)

    return {
        "message": "Developer added successfully",
        "developer": new_developer
    }

@app.put("/developers/{developer_id}")
def update_developer(
    developer_id: int,
    updated_developer: DeveloperCreate
):
    for developer in developers_data:
        if developer["id"] == developer_id:
            developer["name"] = updated_developer.name
            developer["skill"] = updated_developer.skill
            developer["experience"] = updated_developer.experience

            return {
                "message": "Developer updated successfully",
                "developer": developer
            }

    raise HTTPException(
        status_code=404,
        detail="Developer not found"
    )


@app.delete("/developers/{developer_id}")
def delete_developer(developer_id: int):

    for developer in developers_data:
        if developer["id"] == developer_id:
            developers_data.remove(developer)

            return {
                "message": "Developer deleted successfully"
            }

    raise HTTPException(
        status_code=404,
        detail="Developer not found"
    )

@app.get("/developers/{developer_id}")
def get_developer(developer_id: int):

    for developer in developers_data:
        if developer["id"] == developer_id:
            return developer

    raise HTTPException(
        status_code=404,
        detail="Developer not found"
    )


@app.get("/db/developers")
def get_developers(
     search: str = "",
     page: int = Query(1, ge=1),
     limit: int = Query(5, ge=1, le=100),
     sort_by: str = "id",
     sort_order: str = "asc",
     db: Session = Depends(get_db),
     current_user: models.User = Depends(get_current_user)
):
    query = db.query(models.Developer)
    allowed_columns = ["id", "name", "skill", "experience"]
    allowed_orders = ["asc", "desc"]

    if sort_by not in allowed_columns:
        raise HTTPException(
        status_code=400,
        detail="Invalid sorting column"
    )

    if sort_order not in allowed_orders:
        raise HTTPException(
        status_code=400,
        detail="Invalid sorting order"
    )
    offset = (page - 1) * limit
    if search:
        query = query.filter(
           or_( 
               models.Developer.name.ilike(f"%{search}%"),
               models.Developer.skill.ilike(f"%{search}%")
           )
        )
    total_records = query.count()
    total_pages = math.ceil(total_records / limit)
    sort_column = getattr(models.Developer, sort_by)

    if sort_order == "desc":
         query = query.order_by(
        sort_column.desc(),
        models.Developer.id.asc()
    )
    else:
        query = query.order_by(
        sort_column.asc(),
        models.Developer.id.asc()
    )

    developers = query.offset(offset).limit(limit).all()

    return {
    "developers": developers,
    "total_records": total_records,
    "total_pages": total_pages,
    "page": page,
    "limit": limit
}



class DBDeveloperCreate(BaseModel):
    name: str = Field(min_length=1)
    skill: str = Field(min_length=1)
    experience: int = Field(ge=0)

    @field_validator("name", "skill")
    @classmethod
    def validate_text(cls, value):
        if not value.strip():
            raise ValueError("This field cannot be empty or contain only spaces")
        return value.strip()

@app.post("/db/developers")
def add_developer(
    developer: DBDeveloperCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):  
    existing_developer = db.query(models.Developer).filter(
    func.lower(models.Developer.name) == developer.name.lower(),
    func.lower(models.Developer.skill) == developer.skill.lower()
    ).first() 
    print("Existing developer:", existing_developer)
    if existing_developer:
      raise HTTPException(
      status_code=409,
      detail="Developer already exists"
    )
    
    new_developer = models.Developer(
        name=developer.name,
        skill=developer.skill,
        experience=developer.experience
    )

    db.add(new_developer)
    db.commit()
    db.refresh(new_developer)

    return {
        "message": "Developer saved successfully",
        "developer": {
            "id": new_developer.id,
            "name": new_developer.name,
            "skill": new_developer.skill,
            "experience": new_developer.experience
        }
    }


@app.get("/db/developers/{developer_id}")
def get_developer(developer_id: int, db: Session = Depends(get_db), 
                  current_user: models.User = Depends(get_current_user)):

    developer = db.query(models.Developer).filter(
        models.Developer.id == developer_id
    ).first()

    if developer is None:
        raise HTTPException(
            status_code=404,
            detail="Developer not found"
        )

    return developer


@app.put("/db/developers/{developer_id}")
def update_developer(
    developer_id: int,
    developer_data: DeveloperCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    developer = db.query(models.Developer).filter(
        models.Developer.id == developer_id
    ).first()

    if developer is None:
        raise HTTPException(
            status_code=404,
            detail="Developer not found"
        )

    developer.name = developer_data.name
    developer.skill = developer_data.skill
    developer.experience = developer_data.experience

    db.commit()
    db.refresh(developer)

    return {
        "message": "Developer updated successfully",
        "developer": developer
    }


@app.delete("/db/developers/{developer_id}")
def delete_developer(
    developer_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin)
):
    developer = db.query(models.Developer).filter(
        models.Developer.id == developer_id
    ).first()

    if developer is None:
        raise HTTPException(
            status_code=404,
            detail="Developer not found"
        )

    db.delete(developer)
    db.commit()

    return {
        "message": "Developer deleted successfully"
    }

