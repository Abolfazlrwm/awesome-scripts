from .private import router as private_router
from .group import router as group_router
from .group_admin import router as group_admin_router
from .events import router as events_router
from .admin import router as admin_router
from .inline import router as inline_router

__all__ = [
    "private_router",
    "group_router",
    "group_admin_router",
    "events_router",
    "admin_router",
    "inline_router",
]
