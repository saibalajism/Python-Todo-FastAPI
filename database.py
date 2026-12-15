#from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import  DeclarativeBase

db_url = "mysql+aiomysql://root:Balajisai%401234%23@localhost:3306/python_sample"

Async_engine= create_async_engine(db_url)

AsyncSessionLocal = async_sessionmaker(Async_engine, class_= AsyncSession, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session