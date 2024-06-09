# -*- coding: utf-8 -*-

from enum import Enum

from pydantic import BaseModel, Field

from app.core.config import settings


class WebhookTopicEnum(str, Enum):
    sales = settings.SALES_TOPIC_LITERAL
    pricing = settings.PRICING_TOPIC_LITERAL


class WebhookRequest(BaseModel):
    topic: WebhookTopicEnum
    # We're assuming that the webhook messages are plain text strings between 10 and 255 chars
    description: str = Field(
        max_length=settings.DESCRIPTION_MAX_LEN,
        min_length=settings.DESCRIPTION_MIN_LEN,
    )

    class Config:
        schema_extra: dict = {
            'examples': [
                {
                    'topic': 'Sales',
                    'description': 'This is a text example',
                },
                {
                    'topic': 'Pricing',
                    'description': 'This is a text example',
                },
            ]
        }
