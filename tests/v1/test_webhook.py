# -*- coding: utf-8 -*-

import random
import string
from functools import partial

import pytest
from fastapi import status
from httpx import AsyncClient

from app.core.config import settings
from app.main import app


@pytest.mark.asyncio
async def test_empty_payload_error():
    async with AsyncClient(app=app, base_url=f'http://{settings.PROJECT_NAME}') as test_client:
        response = await test_client.post(
            url='/api/v1/webhook/',
        )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    assert response.json() == {
        'detail': [
            {
                'loc': [
                    'body'
                ],
                'msg': 'field required',
                'type': 'value_error.missing'
            }
        ]
    }


@pytest.mark.asyncio
async def test_non_supported_topic_error():
    async with AsyncClient(app=app, base_url=f'http://{settings.PROJECT_NAME}') as test_client:
        response = await test_client.post(
            url='/api/v1/webhook/',
            json={
                'topic': 'Not supported',
                'description': 'Test description',
            }
        )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    assert response.json() == {
        'detail': [
            {
                'loc': [
                    'body',
                    'topic'
                ],
                'msg': "value is not a valid enumeration member; permitted: 'Sales', 'Pricing'",
                'type': 'type_error.enum',
                'ctx': {
                    'enum_values': [
                        'Sales',
                        'Pricing',
                    ]
                }
            }
        ]
    }


@pytest.mark.asyncio
async def test_too_short_description_length_format_error():
    async with AsyncClient(app=app, base_url=f'http://{settings.PROJECT_NAME}') as test_client:
        response = await test_client.post(
            url='/api/v1/webhook/',
            json={
                'topic': 'Sales',
                'description': 'Test',
            }
        )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    assert response.json() == {
        'detail': [
            {
                'loc': [
                    'body',
                    'description'
                ],
                'msg': 'ensure this value has at least 10 characters',
                'type': 'value_error.any_str.min_length',
                'ctx': {
                    'limit_value': 10
                }
            }
        ]
    }


@pytest.mark.asyncio
async def test_too_long_description_length_format_error():
    async with AsyncClient(app=app, base_url=f'http://{settings.PROJECT_NAME}') as test_client:
        response = await test_client.post(
            url='/api/v1/webhook/',
            json={
                'topic': 'Sales',
                'description': ''.join(
                    random.choice(string.ascii_letters) for _ in range(settings.DESCRIPTION_MAX_LEN + 1)
                ),
            }
        )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    assert response.json() == {
        'detail': [
            {
                'loc': [
                    'body',
                    'description'
                ],
                'msg': 'ensure this value has at most 255 characters',
                'type': 'value_error.any_str.max_length',
                'ctx': {
                    'limit_value': 255
                }
            }
        ]
    }


@pytest.mark.asyncio
async def test_method_not_allowed():
    async with AsyncClient(app=app, base_url=f'http://{settings.PROJECT_NAME}') as test_client:
        for req in (
            partial(test_client.put),
            partial(test_client.delete),
            partial(test_client.head),
            partial(test_client.options),
        ):
            response = await req(
                url='/api/v1/webhook/',
            )
            assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED
