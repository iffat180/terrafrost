from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import alerts, models, schemas
from app.config import settings
from app.database import get_db
from app.dependencies import get_current_user

router = APIRouter(tags=["alerts"])


@router.get("/alerts", response_model=list[schemas.AlertOut])
def list_alerts(db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    return (db.query(models.Alert).join(models.Farm)
            .filter(models.Farm.user_id == user.id)
            .order_by(models.Alert.created_at.desc()).limit(20).all())


@router.post("/alerts/check")
def check_now(db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    return alerts.run_checks(db, user_id=user.id)


def _settings_out(user: models.User) -> dict:
    return {"phone": user.phone,
            "email_configured": bool(settings.smtp_host and settings.alert_from_email),
            "sms_configured": bool(settings.twilio_account_sid and settings.twilio_auth_token
                                   and settings.twilio_from_number)}


@router.get("/settings")
def get_settings(user: models.User = Depends(get_current_user)):
    return _settings_out(user)


@router.put("/settings")
def update_settings(body: schemas.ContactSettings, db: Session = Depends(get_db),
                    user: models.User = Depends(get_current_user)):
    user.phone = body.phone
    db.commit()
    return _settings_out(user)
