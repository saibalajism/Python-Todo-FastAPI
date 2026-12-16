#authentication imports

from datetime import datetime, timedelta, UTC

import jwt

from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash

from config import settings

#authorization imports

from sqlalchemy import select
from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends, HTTPException, status
from database import get_db
import database_models

password_hash= PasswordHash.recommended()

oauth2_Scheme= OAuth2PasswordBearer(tokenUrl="/user/token")


# Password Hashing
def password_hashing(password:str)-> str:
    return password_hash.hash(password)


#Verify Password
def verify_password(plain_password:str, hashed_password:str)-> bool:
    return password_hash.verify(plain_password, hashed_password)


#JWT Token Generation
def create_access_token(data:dict, expires_delta:timedelta | None = None)->str:
    """create a jwt access token"""
    toEncode=data.copy()
    if expires_delta:
        expire= datetime.now(UTC) + expires_delta
    else:
        expire= datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes)
    toEncode.update({"exp":expire})
    encode_jwt=jwt.encode(toEncode, settings.secret_key.get_secret_value(), algorithm=settings.algorithm)
    return encode_jwt

#Verify the generated JWT token
def verify_access_token(token:str)-> str|None:
    try:
        payload= jwt.decode(token, settings.secret_key.get_secret_value(), algorithms=[settings.algorithm],options={"require":["exp","sub"]})
    except jwt.InvalidTokenError:
        return None
    else:
        return payload.get("sub")

async def get_current_user(token:Annotated[str,Depends(oauth2_Scheme)], db: Annotated[AsyncSession, Depends(get_db)])-> database_models.user:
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

current_user= Annotated[database_models.user, Depends(get_current_user)]
