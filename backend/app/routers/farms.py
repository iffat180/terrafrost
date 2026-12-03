from concurrent.futures import ThreadPoolExecutor

import requests
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app import advice, alerts, live, models, schemas, terrain

router = APIRouter(prefix="/farms", tags=["farms"])


def _owned_farm(db: Session, farm_id: int, user: models.User) -> models.Farm:
    farm = db.query(models.Farm).filter(
        models.Farm.id == farm_id, models.Farm.user_id == user.id
    ).first()
    if not farm:
        raise HTTPException(status_code=404, detail="Farm not found")
    return farm


@router.post("", response_model=schemas.FarmOut)
def create_farm(
    farm_in: schemas.FarmCreate,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    # terrain (~9s) and land cover (~30s) are independent lookups - run them
    # at the same time instead of back-to-back, since NLCD's API is slow
    with ThreadPoolExecutor(max_workers=2) as pool:
        features_future = pool.submit(terrain.get_terrain_features, farm_in.lat, farm_in.lng)
        landcover_future = pool.submit(terrain.get_landcover, farm_in.lat, farm_in.lng)
        features = features_future.result()
        landcover = landcover_future.result()

    farm = models.Farm(
        user_id=user.id,
        name=farm_in.name,
        lat=farm_in.lat,
        lng=farm_in.lng,
        frost_threshold_c=farm_in.frost_threshold_c,
        heat_threshold_c=farm_in.heat_threshold_c,
        crop=farm_in.crop,
        elevation_m=features["elevation_m"],
        slope_deg=features["slope_deg"],
        aspect_deg=features["aspect_deg"],
        nlcd_class=landcover,
    )
    db.add(farm)
    db.commit()
    db.refresh(farm)
    return farm


@router.get("", response_model=list[schemas.FarmOut])
def list_farms(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return db.query(models.Farm).filter(models.Farm.user_id == user.id).all()


@router.patch("/{farm_id}", response_model=schemas.FarmOut)
def update_farm(
    farm_id: int,
    changes: schemas.FarmUpdate,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    farm = _owned_farm(db, farm_id, user)
    for field, value in changes.model_dump(exclude_unset=True).items():
        if value is None and field != "crop":
            continue
        setattr(farm, field, value)
    db.commit()
    db.refresh(farm)
    return farm


@router.delete("/{farm_id}", status_code=204)
def delete_farm(
    farm_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    db.delete(_owned_farm(db, farm_id, user))
    db.commit()


@router.get("/{farm_id}/frost-risk", response_model=schemas.FrostRisk)
def get_frost_risk(
    farm_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return alerts.farm_risk(_owned_farm(db, farm_id, user))


@router.get("/{farm_id}/live")
def get_live_check(
    farm_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    farm = _owned_farm(db, farm_id, user)
    try:
        return live.live_check(farm.lat, farm.lng)
    except requests.RequestException:
        raise HTTPException(status_code=503, detail="Live readings are unavailable right now")


@router.post("/{farm_id}/advice", response_model=schemas.Advice)
def get_advice(
    farm_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    farm = _owned_farm(db, farm_id, user)
    return advice.recommend(alerts.farm_risk(farm), farm.crop, farm.nlcd_class)
