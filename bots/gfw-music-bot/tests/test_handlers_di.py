import inspect
import pytest
from handlers.private import router as private_router
from handlers.group import router as group_router
from handlers.group_admin import router as group_admin_router
from middlewares.db import DependencyInjectionMiddleware

DI_KEYS = {"repo", "gfw_client", "downloader", "query_parser", "settings"}
EVENT_PARAMS = {"message", "callback", "callback_query", "event", "bot", "state"}


def check_router_handlers(router):
    for observer_name, observer in router.observers.items():
        for handler in observer.handlers:
            func = handler.callback
            sig = inspect.signature(func)
            for param_name in sig.parameters:
                if param_name in EVENT_PARAMS:
                    continue
                assert param_name in DI_KEYS, (
                    f"Handler '{func.__name__}' in router '{router.name}' expects parameter '{param_name}', "
                    f"which is not injected by DependencyInjectionMiddleware!"
                )


def test_private_handlers_di():
    check_router_handlers(private_router)


def test_group_handlers_di():
    check_router_handlers(group_router)


def test_group_admin_handlers_di():
    check_router_handlers(group_admin_router)
