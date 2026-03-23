from datetime import date

from fastapi import Cookie, Depends, FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.api.v1.router import api_router
from app.core.security import create_access_token, decode_access_token
from app.crud import approval as approval_crud
from app.crud import customer as customer_crud
from app.crud import estimate as estimate_crud
from app.crud import item_master as master_crud
from app.crud import project as project_crud
from app.crud import user as user_crud
from app.database import get_db
from app.models.user import User

app = FastAPI(title="見積積算システム", version="1.0.0")
app.include_router(api_router)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

templates = Jinja2Templates(directory="app/templates")

STATUS_LABELS = {
    "draft": "下書き",
    "pending_approval": "承認待ち",
    "approved": "承認済み",
    "rejected": "却下",
    "sent": "送付済み",
    "accepted": "受注",
    "cancelled": "取消",
}
TYPE_LABELS = {"material": "材料費", "labor": "労務費", "expense": "諸経費"}
APPROVAL_STATUS_LABELS = {"pending": "承認待ち", "approved": "承認", "rejected": "却下"}
PROJECT_STATUS_LABELS = {"active": "進行中", "completed": "完了", "cancelled": "取消"}


def _get_user_or_none(access_token: str | None, db: Session) -> User | None:
    if not access_token:
        return None
    payload = decode_access_token(access_token)
    if not payload:
        return None
    return user_crud.get_by_id(db, int(payload["sub"]))


# --- Page Routes ---


@app.get("/", response_class=HTMLResponse)
def root():
    return RedirectResponse(url="/dashboard")


@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@app.post("/login", response_class=HTMLResponse)
def login_submit(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    user = user_crud.authenticate(db, username, password)
    if not user:
        return templates.TemplateResponse(
            "login.html", {"request": request, "error": "ユーザー名またはパスワードが正しくありません"}
        )
    token = create_access_token(data={"sub": str(user.id), "role": user.role})
    response = RedirectResponse(url="/dashboard", status_code=302)
    response.set_cookie(key="access_token", value=token, httponly=True, samesite="lax", max_age=3600)
    return response


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard_page(
    request: Request,
    access_token: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
):
    user = _get_user_or_none(access_token, db)
    if not user:
        return RedirectResponse(url="/login")

    total = estimate_crud.count(db)
    pending = estimate_crud.count(db, status="pending_approval")
    approved = estimate_crud.count(db, status="approved")
    drafts = estimate_crud.count(db, status="draft")
    recent = estimate_crud.get_all(db, limit=10)
    pending_approvals = approval_crud.get_pending_by_approver(db, user.id)

    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "current_user": user,
        "active_page": "dashboard",
        "stats": {"total_estimates": total, "pending_approvals": len(pending_approvals), "approved": approved, "drafts": drafts},
        "recent_estimates": recent,
        "pending_approvals": pending_approvals,
        "status_labels": STATUS_LABELS,
    })


@app.get("/estimates", response_class=HTMLResponse)
def estimates_page(
    request: Request,
    skip: int = 0,
    limit: int = 20,
    status: str | None = None,
    project_id: int | None = None,
    q: str | None = None,
    access_token: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
):
    user = _get_user_or_none(access_token, db)
    if not user:
        return RedirectResponse(url="/login")

    estimates = estimate_crud.get_all(db, skip=skip, limit=limit, status=status, project_id=project_id, q=q)
    total = estimate_crud.count(db, status=status, project_id=project_id, q=q)

    return templates.TemplateResponse("estimates/list.html", {
        "request": request,
        "current_user": user,
        "active_page": "estimates",
        "estimates": estimates,
        "total": total,
        "skip": skip,
        "limit": limit,
        "status_filter": status,
        "q": q,
        "status_labels": STATUS_LABELS,
    })


@app.get("/estimates/new", response_class=HTMLResponse)
def estimate_create_page(
    request: Request,
    access_token: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
):
    user = _get_user_or_none(access_token, db)
    if not user:
        return RedirectResponse(url="/login")

    projects = project_crud.get_all(db)

    return templates.TemplateResponse("estimates/create.html", {
        "request": request,
        "current_user": user,
        "active_page": "estimates",
        "projects": projects,
        "today": date.today().isoformat(),
        "edit_mode": False,
        "estimate": None,
    })


@app.get("/estimates/{estimate_id}", response_class=HTMLResponse)
def estimate_detail_page(
    request: Request,
    estimate_id: int,
    access_token: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
):
    user = _get_user_or_none(access_token, db)
    if not user:
        return RedirectResponse(url="/login")

    estimate = estimate_crud.get_by_id(db, estimate_id)
    if not estimate:
        return RedirectResponse(url="/estimates")

    approvals = approval_crud.get_by_estimate(db, estimate_id)
    approvers = user_crud.get_all(db)

    return templates.TemplateResponse("estimates/detail.html", {
        "request": request,
        "current_user": user,
        "active_page": "estimates",
        "estimate": estimate,
        "approvals": approvals,
        "approvers": [u for u in approvers if u.id != user.id],
        "status_labels": STATUS_LABELS,
        "type_labels": TYPE_LABELS,
        "approval_status_labels": APPROVAL_STATUS_LABELS,
    })


@app.get("/estimates/{estimate_id}/edit", response_class=HTMLResponse)
def estimate_edit_page(
    request: Request,
    estimate_id: int,
    access_token: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
):
    user = _get_user_or_none(access_token, db)
    if not user:
        return RedirectResponse(url="/login")

    estimate = estimate_crud.get_by_id(db, estimate_id)
    if not estimate:
        return RedirectResponse(url="/estimates")

    projects = project_crud.get_all(db)

    return templates.TemplateResponse("estimates/create.html", {
        "request": request,
        "current_user": user,
        "active_page": "estimates",
        "projects": projects,
        "today": date.today().isoformat(),
        "edit_mode": True,
        "estimate": estimate,
    })


@app.get("/customers", response_class=HTMLResponse)
def customers_page(
    request: Request,
    q: str | None = None,
    access_token: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
):
    user = _get_user_or_none(access_token, db)
    if not user:
        return RedirectResponse(url="/login")

    customers = customer_crud.get_all(db, q=q)

    return templates.TemplateResponse("customers/list.html", {
        "request": request,
        "current_user": user,
        "active_page": "customers",
        "customers": customers,
        "q": q,
    })


@app.get("/projects", response_class=HTMLResponse)
def projects_page(
    request: Request,
    access_token: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
):
    user = _get_user_or_none(access_token, db)
    if not user:
        return RedirectResponse(url="/login")

    projects = project_crud.get_all(db)
    customers = customer_crud.get_all(db)

    return templates.TemplateResponse("projects/list.html", {
        "request": request,
        "current_user": user,
        "active_page": "projects",
        "projects": projects,
        "customers": customers,
        "project_status_labels": PROJECT_STATUS_LABELS,
    })


@app.get("/masters", response_class=HTMLResponse)
def masters_page(
    request: Request,
    category: str | None = None,
    q: str | None = None,
    access_token: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
):
    user = _get_user_or_none(access_token, db)
    if not user:
        return RedirectResponse(url="/login")

    masters = master_crud.get_all(db, category=category, q=q)

    return templates.TemplateResponse("masters/list.html", {
        "request": request,
        "current_user": user,
        "active_page": "masters",
        "masters": masters,
        "category": category,
        "q": q,
        "type_labels": TYPE_LABELS,
    })
