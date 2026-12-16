from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated
from schemas import TodoCreate, TodoCreateResponse
import database_models
from database import get_db

#Authorizatoin
from auth import current_user

router = APIRouter()

@router.get("/all", response_model=list[TodoCreateResponse])
async def get_All_todos(currentUser:current_user, db: Annotated[AsyncSession, Depends(get_db)]):
    todo_all=await db.execute(select(database_models.todo).where(database_models.todo.user_id==currentUser.id))

    return todo_all.scalars().all()


@router.post("/add", response_model=TodoCreateResponse)
async def todo_add(todo:TodoCreate, currentUser: current_user, db: Annotated[AsyncSession, Depends(get_db)]):
   # todo_id = len(todos) + 1
    todo=database_models.todo(
        name=todo.name,
        description=todo.description,
        user_id=currentUser.id
    )
    db.add(todo)
    await db.commit()
    await db.refresh(todo)
    return todo

@router.get("/{todo_id}", response_model=TodoCreateResponse)
async def get_todo_By_Id(todo_id:int,currentUser:current_user, db: Annotated[AsyncSession, Depends(get_db)]):
    try:
        todo_all=await db.execute(select(database_models.todo).where(database_models.todo.user_id==currentUser.id).filter(database_models.todo.id==todo_id))
        result=todo_all.scalars().first()
        if result is not None:
            return result
        else:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    except:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")


@router.delete("/delete/{todo_id}")
async def delete_todo(todo_id:int, currentUser:current_user, db: Annotated[AsyncSession, Depends(get_db)]):
    try:
        todo_delete=await db.execute(select(database_models.todo).where(database_models.todo.user_id==currentUser.id).filter(database_models.todo.id==todo_id))
        del_result=todo_delete.scalars().first()
        if del_result is not None:
            await db.delete(del_result)
            await db.commit()
            return {"message": f"Todo with id {todo_id} has been deleted successfully"}
        else:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    except:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")

@router.put("/update", response_model=TodoCreateResponse)
async def update_todo(todo: TodoCreateResponse,currentUser:current_user, db: Annotated[AsyncSession, Depends(get_db)]):
    try:
        update_todo=await db.execute(select(database_models.todo).where(database_models.todo.user_id==currentUser.id).filter(database_models.todo.id==todo.id))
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