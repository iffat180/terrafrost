from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import migrate, scheduler
from app.config import settings
from app.routers import alerts, auth, farms, geocode


@asynccontextmanager
async def lifespan(_: FastAPI):
    migrate.run()
    jobs = scheduler.start() if settings.scheduler_enabled else None
    yield
    if jobs:
        jobs.shutdown(wait=False)


app = FastAPI(title="TerraFrost API", lifespan=lifespan)
app.include_router(auth.router)
app.include_router(farms.router)
app.include_router(geocode.router)
app.include_router(alerts.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {"status": "ok"}
