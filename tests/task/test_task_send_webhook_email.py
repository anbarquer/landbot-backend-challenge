# -*- coding: utf-8 -*-

from unittest import mock

import pytest

from app.core.config import settings
from app.core.exception import TaskErrorException
from app.task.webhook import task_send_webhook


def test_send_webhook_email_ok(celery_config):
    with mock.patch('app.infra.email.smtp.smtplib.SMTP_SSL') as mock_smtp_ctx:
        mock_smtp_ctx.return_value.__enter__.return_value.starttls = mock.MagicMock()
        mock_smtp_ctx.return_value.__enter__.return_value.login = mock.MagicMock()

        task_send_webhook(
            topic=settings.PRICING_TOPIC_LITERAL,
            content='This is a test',
        )

        assert mock_smtp_ctx.call_count == 1
        assert mock_smtp_ctx.return_value.__enter__.return_value.starttls.call_count == 1
        assert mock_smtp_ctx.return_value.__enter__.return_value.login.call_count == 1


def test_send_webhook_email_error(celery_config):
    with mock.patch('app.infra.email.smtp.smtplib.SMTP_SSL',
                    side_effect=Exception('[Errno 111] Connection refused')) as mock_smtp_ctx:
        with pytest.raises(TaskErrorException) as exc_info:
            task_send_webhook(
                topic=settings.PRICING_TOPIC_LITERAL,
                content='This is a test',
            )

        err, *_ = exc_info.value.args
        assert mock_smtp_ctx.call_count == 1
        assert err == [
            {
                'loc': [
                    'email'
                ],
                'msg': 'There was an error on send email process: [Errno 111] Connection refused',
                'type': 'error'
            }
        ]
