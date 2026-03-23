from fastapi import APIRouter

from app.api.v1 import approvals, auth, customers, estimates, item_masters, projects, users

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth.router, prefix="/auth", tags=["認証"])
api_router.include_router(users.router, prefix="/users", tags=["ユーザー"])
api_router.include_router(customers.router, prefix="/customers", tags=["顧客"])
api_router.include_router(projects.router, prefix="/projects", tags=["案件"])
api_router.include_router(estimates.router, prefix="/estimates", tags=["見積"])
api_router.include_router(item_masters.router, prefix="/item-masters", tags=["積算マスタ"])
api_router.include_router(approvals.router, prefix="/approvals", tags=["承認"])
