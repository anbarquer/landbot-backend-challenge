# -*- coding: utf-8 -*-

from abc import ABCMeta, abstractmethod
from typing import Any


class WebhookRepo(metaclass=ABCMeta):

    @abstractmethod
    def execute_webhook(
        self,
        *args,
        **kwargs,
    ) -> Any:
        raise NotImplementedError
