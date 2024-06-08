# -*- coding: utf-8 -*-

from fastapi import APIRouter, status, Body

from app.domain.entities.webhook import WebhookRequest
from app.task.webhook import task_send_webhook

router = APIRouter()


@router.post(
    path='/',
    status_code=status.HTTP_200_OK,
)
def execute_webhook(
    webhook: WebhookRequest = Body(...)
) -> None:
    task_send_webhook.apply_async(
        (webhook.topic, webhook.description,)
    )
