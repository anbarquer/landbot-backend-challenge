# -*- coding: utf-8 -*-

import os
from ast import literal_eval
from typing import Union

from pydantic import BaseSettings, AnyHttpUrl, validator, BaseModel


class Settings(BaseSettings):
    # Base
    PROJECT_NAME: str = os.environ.get('PROJECT_NAME', 'landbot-backend-challenge')
    API_PREFIX: str = os.environ.get('API_PREFIX', '/api/v1')
    API_PORT: int = int(os.environ.get('API_PORT', '5000'))
    OPENAPI_URL: str = os.environ.get('OPENAPI_URL', '/openapi.json')
    BACKEND_CORS_ORIGINS: list[Union[AnyHttpUrl | str]] = literal_eval(os.environ.get('BACKEND_CORS_ORIGINS', '["*"]'))
    HEALTH_CHECK_ENDPOINT: str = os.environ.get('HEALTH_CHECK_ENDPOINT', '/health-check/')

    # Validation
    DESCRIPTION_MAX_LEN: int = int(os.environ.get('DESCRIPTION_MAX_LEN', '255'))
    DESCRIPTION_MIN_LEN: int = int(os.environ.get('DESCRIPTION_MIN_LEN', '10'))

    # Topics
    SALES_TOPIC_LITERAL: str = os.environ.get('SALES_TOPIC_LITERAL', 'Sales')
    PRICING_TOPIC_LITERAL: str = os.environ.get('PRICING_TOPIC_LITERAL', 'Pricing')

    # Channels
    CHANNEL_EMAIL_SUBJECT: str = os.environ.get('CHANNEL_EMAIL_SUBJECT', 'Landbot backend challenge')
    CHANNEL_EMAIL_FROM: str = os.environ.get('CHANNEL_EMAIL_FROM', 'landbotbackend@landbot.io')
    CHANNEL_EMAIL_TO: str = os.environ.get('CHANNEL_EMAIL_TO', 'landbotbackendreceiver@landbot.io')
    CHANNEL_EMAIL_SERVER: str = os.environ.get('CHANNEL_EMAIL_SERVER', 'localhost')
    CHANNEL_EMAIL_PASSWORD: str = os.environ.get('CHANNEL_EMAIL_PASSWORD', '3meilp4$$')
    CHANNEL_EMAIL_PORT: int = int(os.environ.get('CHANNEL_EMAIL_PORT', '587'))

    CHANNEL_SLACK_TOKEN: str = os.environ.get('CHANNEL_SLACK_TOKEN', 'landbot-backend-channel')
    CHANNEL_SLACK_ID: str = os.environ.get('CHANNEL_SLACK_ID', '0123456789')

    # Celery
    REDIS_HOST: str = os.environ.get(
        'REDIS_HOST',
        'redis',
    )
    REDIS_PORT: str = os.environ.get(
        'REDIS_PORT',
        '6379'
    )
    BACKEND_DB: str = os.environ.get('BACKEND_DB', '1')
    BROKER_DB: str = os.environ.get('BROKER_DB', '1')
    BROKER_URL: str = os.environ.get(
        'BROKER_URL',
        'redis://{host}/{database}'
    )

    MAX_RETRIES: int = int(os.environ.get('MAX_RETRIES', '5'))
    TASKS: list[str] = literal_eval(os.environ.get(
        'TASKS',
        '["app.task.webhook.task_send_webhook"]'
    ))

    @validator(
        'BACKEND_CORS_ORIGINS',
        'TASKS',
        pre=True,
    )
    def assemble_string_from_list(
        cls,
        v: Union[str, list[str]],
    ) -> Union[list[str], str]:  # noqa
        if isinstance(v, str) and not v.startswith('['):
            return [i.strip() for i in v.split(',')]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    class Config:
        case_sensitive = True


settings = Settings()


class LogConfig(BaseModel):
    LOGGER_NAME: str = settings.PROJECT_NAME
    LOG_FORMAT: str = '%(levelprefix)s%(name)s:%(asctime)s:%(filename)s:%(lineno)d:%(message)s'
    LOG_LEVEL: str = os.environ.get('LOG_LEVEL', 'DEBUG')

    # Logging config
    version: int = 1
    disable_existing_loggers: bool = False
    formatters: dict = {
        'default': {
            '()': 'uvicorn.logging.DefaultFormatter',
            'fmt': LOG_FORMAT,
            'datefmt': '%Y-%m-%d %H:%M:%S',
        },
    }
    handlers: dict = {
        'default': {
            'formatter': 'default',
            'class': 'logging.StreamHandler',
            'stream': 'ext://sys.stderr',
        },
        'logfile': {
            'formatter': 'default',
            'class': 'logging.FileHandler',
            'filename': 'command_logs.log',
            'mode': 'a+',
            'delay': True,
        },
    }
    loggers: dict = {
        settings.PROJECT_NAME: {
            'handlers': [
                'default'
            ],
            'level': LOG_LEVEL
        },
        'cli': {
            'handlers': [
                'default',
                'logfile'
            ],
            'level': LOG_LEVEL
        },
    }


logging_config = LogConfig()
