from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from uuid import UUID
from .schemas import CreateNotificationRequest, NotificationResponse
from ..application.services import NotificationService
from ..application.dto import CreateNotificationDTO
from ..infrastructure.repositories import PostgresNotificationRepository
from ..infrastructure.database import get_db


router = APIRouter(prefix="/notifications", tags=["notifications"])


def get_notification_service(db: Session = Depends(get_db)) -> NotificationService:
    repo = PostgresNotificationRepository(db)
    return NotificationService(repo)


@router.post("", response_model=NotificationResponse, status_code=201)
def create_notification(
    req: CreateNotificationRequest,
    service: NotificationService = Depends(get_notification_service),
):
    dto = CreateNotificationDTO(
        user_id=req.user_id,
        title=req.title,
        message=req.message,
        channel=req.channel,
    )
    return service.create_notification(dto)


@router.get("", response_model=list[NotificationResponse])
def list_notifications(
    user_id: UUID | None = Query(None),
    service: NotificationService = Depends(get_notification_service),
):
    if user_id:
        return service.get_user_notifications(user_id)
    return service.list_notifications()


@router.get("/{notification_id}", response_model=NotificationResponse)
def get_notification(
    notification_id: UUID,
    service: NotificationService = Depends(get_notification_service),
):
    try:
        return service.get_notification(notification_id)
    except LookupError:
        raise HTTPException(status_code=404, detail="Notification not found")


@router.patch("/{notification_id}/read", response_model=NotificationResponse)
def mark_as_read(
    notification_id: UUID,
    service: NotificationService = Depends(get_notification_service),
):
    try:
        return service.mark_as_read(notification_id)
    except LookupError:
        raise HTTPException(status_code=404, detail="Notification not found")


@router.delete("/{notification_id}", status_code=204)
def delete_notification(
    notification_id: UUID,
    service: NotificationService = Depends(get_notification_service),
):
    service.delete_notification(notification_id)