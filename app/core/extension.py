# -*- coding: utf-8 -*-

import logging
from logging.config import dictConfig

from celery import Celery
from sentence_transformers import SentenceTransformer

from app.core.config import logging_config, settings

dictConfig(logging_config.dict())
logger = logging.getLogger(settings.PROJECT_NAME)
encoder = SentenceTransformer(settings.NUCLIADB_SENTENCE_TRANSFORMER_MODEL) \
    if settings.NUCLIADB_ENCODER_NEEDED else None

queue: Celery = Celery(
    f'celery-{settings.PROJECT_NAME}',
    broker=f'redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.BROKER_DB}',
    backend=f'redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.BACKEND_DB}',
)

queue.autodiscover_tasks(settings.TASKS)
