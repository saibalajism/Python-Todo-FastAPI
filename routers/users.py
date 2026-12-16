from fastapi import APIRouter, HTTPException, status, Depends

from schemas import userCreate, userCreatePublicResponse, userCreatePrivateResponse, Token
from sqlalchemy import func,select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated
import database_models
from database import get_db

from fastapi.security import OAuth2PasswordRequestForm
from config import settings

from datetime import timedelta, UTC

from auth import (
    oauth2_Scheme,
    password_hashing,
    create_access_token,
    verify_access_token,
    verify_password,
    password_hash,
)
router=APIRouter()


@router.post("/add", response_model=userCreatePrivateResponse)
async def createUser(user:userCreate, db: Annotated[AsyncSession, Depends(get_db)]):
   # todo_id = len(todos) + 1
   result = await db.execute(select(database_models.user.username).where(func.lower(database_models.user.username)==user.username.lower()))
   exsistingUser= result.scalar()
   if exsistingUser:
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail= "username already exsists.")

   result = await db.execute(select(database_models.user.email).where(func.lower(database_models.user.email)==user.email.lower()))
   exsistingUserEmail= result.scalar()
   if exsistingUserEmail:
       raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail= "Email ID already exsists.")
   new_user=database_models.user(
        username=user.username,
        password=password_hashing(user.password),
        email=user.email.lower(),

    )
   db.add(new_user)
   await db.commit()
   await db.refresh(new_user)
   return new_user


@router.post("/token", response_model=Token)
async def login_access_token(form_data:Annotated[OAuth2PasswordRequestForm, Depends()], db: Annotated[AsyncSession, Depends(get_db)]):
   result = await db.execute(select(database_models.user).where(func.lower(database_models.user.email)==form_data.username.lower()))
   user= result.scalar()
   if not user or not verify_password(form_data.password,user.password):
      raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="email or password is incorrect.", headers={"WWW-Authenticate":"Bearer"})
   access_token_expires=timedelta(minutes=settings.access_token_expire_minutes)
   access_token= create_access_token(data={"sub":str(user.id)}, expires_delta=access_token_expires)

   return Token(access_token=access_token, token_type="Bearer")


@router.get("/me", response_model=userCreatePrivateResponse)
async def get_current_user(token:Annotated[str,Depends(oauth2_Scheme)], db: Annotated[AsyncSession, Depends(get_db)]):
   user_id= verify_access_token(token)
   if user_id is None:
      raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid or expired tokens", headers={"www-Authenticate":"Bearer"})
   try:
      user_id_int=int(user_id)
   except (TypeError, ValueError):
      raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid or expired token", headers={"www-Authenticate":"Bearer"})
   result= await db.execute(select(database_models.user).where(database_models.user.id== user_id_int))
   user= result.scalar()
   if not user:
      raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="user not found", headers={"www-Authenticate":"Bearer"})
   return user

      