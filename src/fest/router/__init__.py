from fastapi import APIRouter

from .catalog import router as catalog_router
from .check_payment import router as payment_status_router
from .checkout import router as checkout_router
from .confirm_payment import router as confirmation_router
from .copy_payment_proof import router as archive_proof_router
from .events import router as events_router
from .file import router as file_router
from .interest import router as interest_router
from .my_stay import router as my_stay_router
from .order import router as order_router
from .passes import router as passes_router
from .payment_history import router as history_router
from .payment_webhook import router as webhook_router
from .payment_proof import router as proof_router
from .pending import router as pending_router
from .review import router as review_router
from .review_sponsor import router as review_sponsor_router
from .scan import router as scan_router
from .select import router as select_router
from .sponsors import router as sponsors_router
from .stats import router as stats_router
from .stay import router as stay_router
from .stay_catalog import router as stay_catalog_router
from .stay_payment import router as stay_payment_router

fest_routes = APIRouter(prefix="/api", tags=["Festival"])
fest_routes.include_router(catalog_router)
fest_routes.include_router(payment_status_router)
fest_routes.include_router(checkout_router)
fest_routes.include_router(confirmation_router)
fest_routes.include_router(archive_proof_router)
fest_routes.include_router(webhook_router)
fest_routes.include_router(proof_router)
fest_routes.include_router(events_router)
fest_routes.include_router(select_router)
fest_routes.include_router(stay_router)
fest_routes.include_router(stay_catalog_router)
fest_routes.include_router(stay_payment_router)
fest_routes.include_router(my_stay_router)
fest_routes.include_router(order_router)
fest_routes.include_router(passes_router)
fest_routes.include_router(history_router)
fest_routes.include_router(pending_router)
fest_routes.include_router(review_router)
fest_routes.include_router(review_sponsor_router)
fest_routes.include_router(scan_router)
fest_routes.include_router(stats_router)
fest_routes.include_router(interest_router)
fest_routes.include_router(sponsors_router)
fest_routes.include_router(file_router)
