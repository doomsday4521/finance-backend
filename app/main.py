from fastapi import FastAPI, Request
from app.db.database import engine, Base, SessionLocal
from app.models.models import User
from app.core.logger import logger
from app.core.limiter import limiter
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from app.routes import users, records, summary
import time

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Finance Dashboard API",
    description="Backend for finance dashboard with RBAC",
    version="1.0.0"
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    logger.info(f"Incoming request: {request.method} {request.url}")
    response = await call_next(request)
    duration = time.time() - start_time
    logger.info(f"Completed: {request.method} {request.url} | Status: {response.status_code} | Time: {duration:.2f}s")
    return response

def seed_users():
    db = SessionLocal()
    try:
        if db.query(User).count() == 0:
            default_users = [
                User(name="Admin User", role="admin", status="active"),
                User(name="Analyst User", role="analyst", status="active"),
                User(name="Viewer User", role="viewer", status="active"),
            ]
            db.add_all(default_users)
            db.commit()
            logger.info("✅ Default users seeded")
    finally:
        db.close()

seed_users()

app.include_router(users.router)
app.include_router(records.router)
app.include_router(summary.router)

@app.get("/")
def root():
    return {"message": "Finance Dashboard API is running"}