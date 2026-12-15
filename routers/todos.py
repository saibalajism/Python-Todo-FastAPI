from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated
from schemas import TodoCreate, TodoCreateResponse
import database_models
from database import get_db

router = APIRouter()

@router.get("/all", response_model=list[TodoCreateResponse])
async def get_All_todos(db: Annotated[AsyncSession, Depends(get_db)]):
    todo_all=await db.execute(select(database_models.todo))

    return todo_all.scalars().all()


@router.post("/add", response_model=TodoCreateResponse)
async def todo_add(todo:TodoCreate, db: Annotated[AsyncSession, Depends(get_db)]):
   # todo_id = len(todos) + 1
    todo=database_models.todo(
        name=todo.name,
        description=todo.description
    )
    db.add(todo)
    await db.commit()
    await db.refresh(todo)
    return todo

@router.get("/{todo_id}", response_model=TodoCreateResponse)
async def get_todo_By_Id(todo_id:int, db: Annotated[AsyncSession, Depends(get_db)]):
    try:
        todo_all=await db.execute(select(database_models.todo).filter(database_models.todo.id==todo_id))
        return todo_all.scalars().first()
    except:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")


@router.delete("/delete/{todo_id}")
async def delete_todo(todo_id:int, db: Annotated[AsyncSession, Depends(get_db)]):
    try:
        todo_delete=await db.execute(select(database_models.todo).filter(database_models.todo.id==todo_id))
        await db.delete(todo_delete.scalars().first())
        await db.commit()
        return {"message": f"Todo with id {todo_id} has been deleted successfully"}
    except:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")

@router.put("/update", response_model=TodoCreateResponse)
async def update_todo(todo: TodoCreateResponse, db: Annotated[AsyncSession, Depends(get_db)]):
    try:
        update_todo=await db.execute(select(database_models.todo).filter(database_models.todo.id==todo.id))
        updated_todo=update_todo.scalars().first()

        if updated_todo:
            updated_todo.name=todo.name
            updated_todo.description=todo.description
            await db.commit()
            await db.refresh(updated_todo)
            return updated_todo
        else:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    except:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")