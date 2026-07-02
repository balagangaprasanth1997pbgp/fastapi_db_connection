from fastapi import FastAPI, Depends, HTTPException
from sqlmodel import SQLModel, create_engine, Session, select
import os
from contextlib import asynccontextmanager
from typing import Annotated
from dotenv import load_dotenv
from model import User, CreateUser, UpdateUser

load_dotenv()

engine = create_engine(os.environ.get("DB_URL"), echo=True)

@asynccontextmanager
async def lifespan(app:FastAPI):
    SQLModel.metadata.create_all(engine)
    yield

app = FastAPI(lifespan=lifespan)

def get_session():
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session, Depends(get_session)]

@app.post("/create")
def Create_User(user: CreateUser, session: SessionDep):
    new_user = User.model_validate(user)
    session.add(new_user)
    session.commit()
    session.refresh(new_user)
    return new_user

@app.get("/user", response_model=list[User])
def get_user(session: SessionDep):
    users = session.exec(select(User)).all()
    if not users:
        raise HTTPException(status_code=404, detail="users not exist")

    return users

@app.get("/user/{user_id}", response_model=User)
def get_single_user(user_id: int, session: SessionDep):
    user = session.get(User, user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user

@app.put("/user/{user_id}", response_model=User)
def update_user(user_id: int, updated_user: UpdateUser, session: SessionDep):
    user = session.get(User, user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user_data = updated_user.model_dump(exclude_unset=True)

    for key, value in user_data.items():
        setattr(user, key, value)

    session.add(user)
    session.commit()
    session.refresh(user)

    return user

@app.delete("/user/{user_id}")
def delete_user(user_id: int, session: SessionDep):
    user = session.get(User, user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    session.delete(user)
    session.commit()

    return {"message": "User deleted successfully"}