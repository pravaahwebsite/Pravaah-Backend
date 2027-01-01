from fastapi import APIRouter

from .assign_role import router as assign_role_router
from .google import router as google_router
from .login import router as login_router
from .logout import router as logout_router
from .me import router as me_router
from .profile import router as profile_router
from .register import router as register_router
from .search_participants import router as participant_search_router
from .staff_dashboard import router as dashboard_router
from .staff_records import router as staff_records_router
from .transfer_primary import router as transfer_router

user_routes = APIRouter(prefix="/api", tags=["Accounts"])
user_routes.include_router(register_router)
user_routes.include_router(login_router)
user_routes.include_router(logout_router)
user_routes.include_router(google_router)
user_routes.include_router(me_router)
user_routes.include_router(profile_router)
user_routes.include_router(dashboard_router)
user_routes.include_router(staff_records_router)
user_routes.include_router(participant_search_router)
user_routes.include_router(assign_role_router)
user_routes.include_router(transfer_router)
