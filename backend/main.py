 """FastAPI application entry point for CSE465 Đề K Digital Signature Tool."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.crypto_utils import ALGORITHM_REGISTRY
from routers.sign_router import router as sign_router
from routers.verify_router import router as verify_router

app = FastAPI(
    title="CSE465 Đề K - Digital Signature API",
    version="1.0.0",
    description="API tạo chữ ký số (Module 1) và xác minh / giả lập tấn công (Module 2).",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check() -> dict[str, object]:
    """Return service status and supported signature algorithms."""
    return {
        "status": "ok",
        "algorithms": list(ALGORITHM_REGISTRY.keys()),
    }


app.include_router(sign_router)
app.include_router(verify_router)
