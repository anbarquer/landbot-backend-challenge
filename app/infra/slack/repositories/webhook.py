# -*- coding: utf-8 -*-

from typing import Any

from app.core.config import settings
from app.domain.repositories.webhook import WebhookRepo
from app.infra.slack.client import slack_ctx


class SlackWebHookRepo(WebhookRepo):
    def execute_webhook(
        self,
        content: str,
    ) -> Any:
        with slack_ctx() as slack_client:
            slack_client.chat_postMessage(
                channel=settings.CHANNEL_SLACK_ID,
                text=content,
            )
