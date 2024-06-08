# -*- coding: utf-8 -*-

import smtplib
from contextlib import contextmanager
from smtplib import SMTP_SSL
from typing import ContextManager

from app.core.config import settings
from app.core.exception import TaskErrorException


@contextmanager
def smtp_ctx(
) -> ContextManager[SMTP_SSL]:
    try:
        # Core mail python lib: https://docs.python.org/3.11/library/email.examples.html
        with smtplib.SMTP_SSL(
            host=settings.CHANNEL_EMAIL_SERVER,
            port=settings.CHANNEL_EMAIL_PORT,
        ) as smtp_client:
            smtp_client.starttls()  # TLS. Certificate needed e.g: s.starttls(keyfile=key, certfile=cert)
            smtp_client.login(
                user=settings.CHANNEL_EMAIL_FROM,
                password=settings.CHANNEL_EMAIL_PASSWORD,
            )
            yield smtp_client

    except Exception as exc:
        raise TaskErrorException(
            detail=[
                {
                    'loc': [
                        'email',
                    ],
                    'msg': f'There was an error on send email process: {str(exc)}',
                    'type': 'error',
                }
            ]
        )
