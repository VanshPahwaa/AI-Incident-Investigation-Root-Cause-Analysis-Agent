from app.schema import user_schema
from app.model import user_model


def get_user(id :int, username:str, limit: int):
    print("requested username",username,limit)
    return {"userid":id}


def create_user(user,db):
    print("user details ",user.model_dump())
    new_user=user_model.User(
        username=user.username,
        email=user.email
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {
        "message":"user created successfully",
        "data":new_user
        }
