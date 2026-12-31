from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints

Name = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=100, pattern=r"^[^\x00]+$"),
]
Password = Annotated[str, Field(min_length=10, max_length=128)]


class Login(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class Registration(Login):
    name: Name
    password: Password


class Profile(BaseModel):
    name: Name
    show_evidence: bool


class Account(Profile):
    model_config = ConfigDict(from_attributes=True)
    email: EmailStr
    is_demo: bool = False


class ChangePassword(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: Password


class Reset(BaseModel):
    email: EmailStr


class ResetConfirm(BaseModel):
    email: EmailStr
    otp: Annotated[str, StringConstraints(strip_whitespace=True, min_length=4, max_length=12)]
    new_password: Password
