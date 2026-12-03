"""Runs inside the API process, so run a single API worker (or move this to cron)."""
from apscheduler.schedulers.background import BackgroundScheduler

from app.alerts import run_checks
from app.config import settings
from app.database import SessionLocal


def _job(use_live: bool) -> None:
    with SessionLocal() as db:
        run_checks(db, use_live=use_live)


def start() -> BackgroundScheduler:
    scheduler = BackgroundScheduler(timezone="America/New_York",
                                    job_defaults={"misfire_grace_time": 3600, "coalesce": True})
    scheduler.add_job(_job, "cron", hour=settings.alert_hour, args=[False])
    scheduler.add_job(_job, "cron", hour="21-23,0-6", args=[True])  # hourly overnight
    scheduler.start()
    return scheduler
