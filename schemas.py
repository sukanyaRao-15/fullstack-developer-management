from pydantic import BaseModel, Field,ConfigDict,EmailStr

class UserCreate(BaseModel):
    username: str = Field(min_length=3)
    email: EmailStr
    password: str = Field(min_length=8)

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    role: str

    model_config = ConfigDict(extra="forbid")

class DeveloperCreate(BaseModel):
    name: str
    skill: str
    experience: int

class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)

class RefreshTokenRequest(BaseModel):
    refresh_token: str

