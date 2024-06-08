# -*- coding: utf-8 -*-

from fastapi import status

from app.core.config import settings
from app.core.exception import ErrorException
from app.domain.repositories.webhook import WebhookRepo


class WebhookExecutorUseCase(object):
    email_repo: WebhookRepo
    slack_repo: WebhookRepo

    def __init__(
        self,
        email_repo: WebhookRepo,
        slack_repo: WebhookRepo
    ) -> None:
        self.email_repo = email_repo
        self.slack_repo = slack_repo

    def send_webhook(
        self,
        topic: str,
        content: str,
    ) -> None:

        match topic:
            case settings.SALES_TOPIC_LITERAL:
                return self.slack_repo.execute_webhook(
                    content=content,
                )
            case settings.PRICING_TOPIC_LITERAL:
                return self.email_repo.execute_webhook(
                    content=content,
                )
            case _:
                raise ErrorException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=[
                        {
                            'loc': [
                                'topic',
                            ],
                            'msg': f'Topic {topic} not supported',
                            'type': 'error',
                        }
                    ]
                )
