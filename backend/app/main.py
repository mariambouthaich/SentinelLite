from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api import alerts, analysis, audit, auth, events, exports, rules, stats, users
from app.core.config import get_settings

settings = get_settings()
app = FastAPI(
    title="SentinelLite",
    description="Mini-SIEM de démonstration : journaux synthétiques, règles et alertes.",
    version="1.0.0",
    docs_url="/docs" if settings.enable_docs else None,
    openapi_url="/openapi.json" if settings.enable_docs else None,
    redoc_url=None,
)

for module in (auth, users, events, alerts, rules, stats, analysis, exports, audit):
    app.include_router(module.router)


@app.exception_handler(RequestValidationError)
def validation_error(_: Request, exc: RequestValidationError):
    # On ne renvoie pas la valeur reçue (elle pourrait contenir un mot de passe).
    errors = [{"loc": e["loc"], "msg": e["msg"]} for e in exc.errors()]
    return JSONResponse(status_code=422, content={"detail": errors})


@app.middleware("http")
async def limits_and_headers(request: Request, call_next):
    length = request.headers.get("content-length")
    if length and length.isdigit() and int(length) > settings.max_upload_bytes + 64 * 1024:
        return JSONResponse(status_code=413, content={"detail": "Requête trop volumineuse."})
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/health", tags=["système"])
def health():
    return {"status": "ok"}
