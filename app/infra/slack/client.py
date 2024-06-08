# -*- coding: utf-8 -*-

from contextlib import contextmanager
from typing import ContextManager

from slack_sdk import WebClient

from app.core.config import settings
from app.core.exception import TaskErrorException


@contextmanager
def slack_ctx(
) -> ContextManager[WebClient]:
    try:
        client: WebClient = WebClient(
            token=settings.CHANNEL_SLACK_TOKEN,
        )

        yield client

    except Exception as exc:
        raise TaskErrorException(
            detail=[
                {
                    'loc': [
                        'slack',
                    ],
                    'msg': f'There was an error on send slack message process: {str(exc)}',
                    'type': 'error',
                }
            ]
        )
