from fastapi import FastAPI
from sqlalchemy import select

from database import  Base, Async_engine
from routers import todos,users

from contextlib import asynccontextmanager



#Async function
@asynccontextmanager
async def lifespan(_app: FastAPI):
    async with Async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await Async_engine.dispose()
    
# Sync function
# Base.metadata.create_all(bind=Async_engine)

app= FastAPI(lifespan= lifespan)
app.include_router(todos.router, prefix="/todo",tags=["Todo"])
app.include_router(users.router, prefix="/user", tags=["users"])

    