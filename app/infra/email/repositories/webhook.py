# -*- coding: utf-8 -*-

from typing import Any

from app.core.config import settings
from app.domain.repositories.webhook import WebhookRepo
from app.infra.email.smtp import smtp_ctx


class EmailWebHookRepo(WebhookRepo):
    def execute_webhook(
        self,
        content: str,
    ) -> Any:
        with smtp_ctx() as email_client:
            email_client.sendmail(
                from_addr=settings.CHANNEL_EMAIL_FROM,
                to_addrs=settings.CHANNEL_EMAIL_TO,
                msg=(
                    f'From: {settings.CHANNEL_EMAIL_FROM}\n'
                    f'Subject: {settings.CHANNEL_EMAIL_SUBJECT}\n'
                    f'{content}'
                )
            )
            email_client.quit()
