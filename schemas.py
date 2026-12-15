from pydantic import BaseModel, ConfigDict, EmailStr,Field

class Todo(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    description: str = Field(max_length=100)


class TodoCreate(Todo):
    pass
class TodoCreateResponse(Todo):
    model_config=ConfigDict(from_attributes=True)
    id: int


class user(BaseModel):
    username:str = Field(min_length=1, max_length=50)
    email:EmailStr = Field(min_length=1, max_length=50)

class userCreate(user):
    password:str = Field(min_length=1)
    

class userCreatePublicResponse(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id:int

class userCreatePrivateResponse(userCreatePublicResponse):
    email:EmailStr

class userLogin(user):
    email:EmailStr
    id:int
class Token(BaseModel):
    access_token: str
    token_type: str
