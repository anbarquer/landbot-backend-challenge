# -*- coding: utf-8 -*-

from fastapi import APIRouter

from app.api.v1.endpoints import webhook

v1_router = APIRouter()

v1_router.include_router(webhook.router, prefix='/webhook', tags=['webhook'])
