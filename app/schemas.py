from datetime import datetime
from typing import Optional, Union
from pydantic import BaseModel, ConfigDict, EmailStr, conint

class PostBase(BaseModel):
    title: str
    content: str
    published: bool = True


class PostCreate(PostBase):
    pass


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    created_at: datetime


class PostResponse(PostBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    owner_id: Optional[int] = None
    owner: UserResponse

class PostOut(PostBase):
    Post: PostResponse
    votes: int
    
class UserBase(BaseModel):
    email: EmailStr
    password: str


class UserCreate(UserBase):
    pass



class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    id: Optional[Union[int, str]] = None


class Vote(BaseModel):
    post_id: int
    dir: conint(le=1) # type: ignore