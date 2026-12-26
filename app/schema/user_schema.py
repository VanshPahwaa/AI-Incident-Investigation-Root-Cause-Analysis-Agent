import pydantic
class NewUser(pydantic.BaseModel):
    username:str
    email:pydantic.EmailStr | None = None