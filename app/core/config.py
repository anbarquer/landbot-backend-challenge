# -*- coding: utf-8 -*-

import os
from ast import literal_eval
from typing import Union, Optional

from pydantic import BaseSettings, AnyHttpUrl, validator, BaseModel


class Settings(BaseSettings):
    # Base
    PROJECT_NAME: str = os.environ.get('PROJECT_NAME', 'landbot-backend-challenge')
    API_PREFIX: str = os.environ.get('API_PREFIX', '/api/v1')
    API_PORT: int = int(os.environ.get('API_PORT', '5000'))
    OPENAPI_URL: str = os.environ.get('OPENAPI_URL', '/openapi.json')
    BACKEND_CORS_ORIGINS: list[Union[AnyHttpUrl | str]] = literal_eval(os.environ.get('BACKEND_CORS_ORIGINS', '["*"]'))
    HEALTH_CHECK_ENDPOINT: str = os.environ.get('HEALTH_CHECK_ENDPOINT', '/health-check/')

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
        '["app.task.resource.task_create_resource", "app.task.resource.task_update_resource"]'
    ))

    # NucliaDB
    NUCLIADB_BASE_URL: AnyHttpUrl = os.environ.get('NUCLIADB_BASE_URL', 'http://nucliadb:8080')
    NUCLIADB_KB_DEFAULT_NAME: str = os.environ.get('NUCLIADB_KB_DEFAULT_NAME', 'nuclia-code-testing-kb')
    NUCLIADB_CHALLENGE_DATASET: str = os.environ.get('NUCLIADB_CHALLENGE_DATASET', 'ag_news')
    NUCLIADB_SENTENCE_TRANSFORMER_MODEL: str = os.environ.get(
        'NUCLIADB_SENTENCE_TRANSFORMER_MODEL',
        'all-MiniLM-L6-v2'
    )
    NUCLIADB_ENV: str = os.environ.get('NUCLIADB_ENV', 'OSS')
    NUCLIADB_DATA_SEED: int = int(os.environ.get('NUCLIADB_DATA_SEED', '42'))
    NUCLIADB_ENCODER_NEEDED: bool = os.environ.get('NUCLIADB_ENCODER_NEEDED', 'False')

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

    @validator(
        'NUCLIADB_ENCODER_NEEDED',
        pre=True
    )
    def yaml_type_conversion(
            cls,
            v: Optional[str],
    ) -> bool:
        if v is None:
            return False
        elif isinstance(v, str):
            return True if v == 'True' else False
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
