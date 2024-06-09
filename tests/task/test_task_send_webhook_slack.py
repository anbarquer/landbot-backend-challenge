# -*- coding: utf-8 -*-

from unittest import mock

import pytest

from app.core.config import settings
from app.core.exception import TaskErrorException
from app.task.webhook import task_send_webhook


def test_send_webhook_slack_ok(celery_config):
    with mock.patch('app.infra.slack.client.WebClient', return_value=mock.MagicMock()) as mock_slack_ctx:
        mock_slack_ctx.return_value.chat_postMessage = mock.MagicMock()

        task_send_webhook(
            topic=settings.SALES_TOPIC_LITERAL,
            content='This is a test',
        )

        assert mock_slack_ctx.call_count == 1
        assert mock_slack_ctx.return_value.chat_postMessage.call_count == 1


def test_send_webhook_slack_error(celery_config):
    with mock.patch('app.infra.slack.client.WebClient',
                    side_effect=Exception(
                        "The request to the Slack API failed. (url: https://www.slack.com/api/chat.postMessage)\n",
                        "The server responded with: {'ok': False, 'error': 'invalid_auth'}, 'type': 'error'}])"
                    )) as mock_slack_ctx:
        with pytest.raises(TaskErrorException) as exc_info:
            task_send_webhook(
                topic=settings.SALES_TOPIC_LITERAL,
                content='This is a test',
            )

        err, *_ = exc_info.value.args
        assert mock_slack_ctx.call_count == 1
        assert err == [
            {
                'loc': [
                    'slack'
                ],
                'msg': 'There was an error on send slack message process: (\'The request to the Slack API failed. '
                       '(url: https://www.slack.com/api/chat.postMessage)\\n\', '
                       '"The server responded with: {\'ok\': False, \'error\': \'invalid_auth\'},'
                       ' \'type\': \'error\'}])")', 'type': 'error'
            }
        ]
