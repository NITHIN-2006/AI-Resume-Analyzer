from fastapi import APIRouter, Depends, HTTPException, status, Query
from datetime import datetime
from typing import Optional

from app.auth.dependencies import get_current_user
from app.schemas.planner_schemas import (
    CreateEventRequest, UpdateEventRequest, CreateTodoRequest, UpdateTodoRequest,
)
from app.services.planner_service import planner_service
from app.models.planner_event_model import PlannerEventModel
from app.models.todo_model import TodoModel
from app.utils.response_builder import success_response, error_response

router = APIRouter(tags=["planner"])


# ---------- Calendar events ----------

@router.post("/planner/events")
async def create_event(payload: CreateEventRequest, current_user: dict = Depends(get_current_user)):
    event = await planner_service.create_event(
        user_id=str(current_user["_id"]),
        title=payload.title,
        event_type=payload.event_type,
        event_date=payload.event_date,
        description=payload.description,
        related_interview_id=payload.related_interview_id,
    )
    return success_response("Event created", data=PlannerEventModel.to_public_dict(event))


@router.get("/planner/events")
async def list_events(
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    event_type: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user),
):
    events = await planner_service.list_events(
        user_id=str(current_user["_id"]), start_date=start_date, end_date=end_date, event_type=event_type
    )
    return success_response("Events fetched", data=[PlannerEventModel.to_public_dict(e) for e in events])


@router.get("/planner/events/{event_id}")
async def get_event(event_id: str, current_user: dict = Depends(get_current_user)):
    event = await planner_service.planner_repo.find_by_id(event_id)
    if event is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")
    if event["user_id"] != str(current_user["_id"]):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized for this event")
    return success_response("Event fetched", data=PlannerEventModel.to_public_dict(event))


@router.put("/planner/events/{event_id}")
async def update_event(event_id: str, payload: UpdateEventRequest, current_user: dict = Depends(get_current_user)):
    event = await planner_service.planner_repo.find_by_id(event_id)
    if event is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")
    if event["user_id"] != str(current_user["_id"]):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized for this event")

    updated = await planner_service.update_event(event_id, payload.model_dump())
    return success_response("Event updated", data=PlannerEventModel.to_public_dict(updated))


@router.delete("/planner/events/{event_id}")
async def delete_event(event_id: str, current_user: dict = Depends(get_current_user)):
    event = await planner_service.planner_repo.find_by_id(event_id)
    if event is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")
    if event["user_id"] != str(current_user["_id"]):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized for this event")

    await planner_service.delete_event(event_id)
    return success_response("Event deleted")


# ---------- Todos ----------

@router.post("/todos")
async def create_todo(payload: CreateTodoRequest, current_user: dict = Depends(get_current_user)):
    todo = await planner_service.create_todo(
        user_id=str(current_user["_id"]),
        title=payload.title,
        description=payload.description,
        due_date=payload.due_date,
        priority=payload.priority,
    )
    return success_response("Todo created", data=TodoModel.to_public_dict(todo))


@router.get("/todos")
async def list_todos(
    status_filter: Optional[str] = Query(None, alias="status"),
    current_user: dict = Depends(get_current_user),
):
    todos = await planner_service.list_todos(user_id=str(current_user["_id"]), status=status_filter)
    return success_response("Todos fetched", data=[TodoModel.to_public_dict(t) for t in todos])


@router.put("/todos/{todo_id}")
async def update_todo(todo_id: str, payload: UpdateTodoRequest, current_user: dict = Depends(get_current_user)):
    todo = await planner_service.todo_repo.find_by_id(todo_id)
    if todo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    if todo["user_id"] != str(current_user["_id"]):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized for this todo")

    updated = await planner_service.update_todo(todo_id, payload.model_dump())
    return success_response("Todo updated", data=TodoModel.to_public_dict(updated))


@router.delete("/todos/{todo_id}")
async def delete_todo(todo_id: str, current_user: dict = Depends(get_current_user)):
    todo = await planner_service.todo_repo.find_by_id(todo_id)
    if todo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    if todo["user_id"] != str(current_user["_id"]):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized for this todo")

    await planner_service.delete_todo(todo_id)
    return success_response("Todo deleted")