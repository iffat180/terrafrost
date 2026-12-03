"""The scheduled checks that turn forecasts into alerts."""
import logging

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import frost_model, live, models, notify

log = logging.getLogger(__name__)


def farm_risk(farm: models.Farm) -> dict:
    return frost_model.predict_frost_risk(
        lat=farm.lat, lng=farm.lng,
        elevation_m=farm.elevation_m, slope_deg=farm.slope_deg, aspect_deg=farm.aspect_deg,
        nlcd_class=farm.nlcd_class, frost_threshold_c=farm.frost_threshold_c,
        heat_threshold_c=farm.heat_threshold_c,
    )


def _create(db: Session, farm: models.Farm, night: str, kind: str, message: str) -> bool:
    alert = models.Alert(farm_id=farm.id, night=night, kind=kind, message=message)
    db.add(alert)
    try:
        db.commit()  # claim first: a duplicate fails here and is never sent twice
    except IntegrityError:
        db.rollback()
        return False
    alert.delivery = notify.deliver(farm.owner.email, farm.owner.phone,
                                    f"TerraFrost alert: {farm.name}", message)
    db.commit()
    return True


def check_farm(db: Session, farm: models.Farm, use_live: bool = False) -> int:
    risk = farm_risk(farm)
    night, created = risk["night"], 0
    if use_live:
        bias = live.live_check(farm.lat, farm.lng)["bias_c"]
        if bias is not None and bias < 0:
            low = round(risk["adjusted_low_c"] + bias, 1)
            if low <= farm.frost_threshold_c:
                created += _create(db, farm, night, "frost_live",
                    f"{farm.name}: live readings are {abs(bias)}°C colder than forecast. "
                    f"Estimated low on {night} is now {low}°C.")
        return created
    if risk["risk"] == "frost likely":
        created += _create(db, farm, night, "frost",
            f"{farm.name}: frost likely on {night}. Estimated low {risk['adjusted_low_c']}°C.")
    if risk["heat_risk"] == "heat stress likely":
        created += _create(db, farm, night, "heat",
            f"{farm.name}: heat stress likely on {night}. Forecast high {risk['forecast_high_c']}°C.")
    return created


def run_checks(db: Session, use_live: bool = False, user_id: int | None = None) -> dict:
    query = db.query(models.Farm).filter(models.Farm.alerts_enabled.is_(True))
    if user_id is not None:
        query = query.filter(models.Farm.user_id == user_id)
    checked = created = failed = 0
    for farm in query.all():
        farm_id = farm.id
        try:
            created += check_farm(db, farm, use_live)
            checked += 1
        except Exception:
            db.rollback()
            failed += 1
            log.exception("Alert check failed for farm %s", farm_id)
    return {"checked": checked, "created": created, "failed": failed}
