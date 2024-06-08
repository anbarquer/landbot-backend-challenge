# -*- coding: utf-8 -*-

from app.core.config import settings
from app.core.exception import TaskErrorException
from app.core.extension import queue
from app.domain.use_cases.webhook import WebhookExecutorUseCase
from app.infra.email.repositories.webhook import EmailWebHookRepo
from app.infra.slack.repositories.webhook import SlackWebHookRepo

use_case: WebhookExecutorUseCase = WebhookExecutorUseCase(
    email_repo=EmailWebHookRepo(),
    slack_repo=SlackWebHookRepo(),
)


@queue.task(
    autoretry_for=(
        TaskErrorException,
    ),
    retry_kwargs={
        'max_retries': settings.MAX_RETRIES
    }
)
def task_send_webhook(
    topic: str,
    content: str,
) -> None:
    use_case.send_webhook(
        topic=topic,
        content=content,
    )
