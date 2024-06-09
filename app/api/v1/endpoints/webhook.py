# -*- coding: utf-8 -*-

from fastapi import APIRouter, status, Body
from fastapi.responses import Response

from app.domain.entities.webhook import WebhookRequest
from app.task.webhook import task_send_webhook

router = APIRouter()


@router.post(
    path='/',
    status_code=status.HTTP_200_OK,
)
async def execute_webhook(
    webhook: WebhookRequest = Body(...)
) -> Response:
    task_send_webhook.apply_async(
        (webhook.topic, webhook.description,)
    )
