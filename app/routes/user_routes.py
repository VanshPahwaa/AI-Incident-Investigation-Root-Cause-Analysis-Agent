from fastapi import Depends
import fastapi

from app.schema import user_schema
from app.controller import user_controller
from app import database

router=fastapi.APIRouter()

@router.get("/{id}")
def get_user(id :int, username:str, limit: int):
    return user_controller.get_user(id,username,limit) 

@router.post("/")
def create_user(user:user_schema.NewUser,db= Depends(database.get_db)):
    return user_controller.create_user(user,db)
  
