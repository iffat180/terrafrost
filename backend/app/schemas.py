from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    email: EmailStr

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class FarmCreate(BaseModel):
    name: str
    lat: float
    lng: float
    frost_threshold_c: float = 0.0
    heat_threshold_c: float = 32.0
    crop: str | None = Field(default=None, max_length=80)


class FarmUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    frost_threshold_c: float | None = Field(default=None, ge=-30, le=15)
    heat_threshold_c: float | None = Field(default=None, ge=15, le=55)
    crop: str | None = Field(default=None, max_length=80)
    alerts_enabled: bool | None = None


class AlertOut(BaseModel):
    id: int
    farm_id: int
    night: str
    kind: str
    message: str
    delivery: str
    created_at: datetime

    class Config:
        from_attributes = True


class ContactSettings(BaseModel):
    phone: str | None = Field(default=None, pattern=r"^\+[1-9]\d{7,14}$")


class Advice(BaseModel):
    source: str  # "ai" or "rules"
    text: str


class FrostRisk(BaseModel):
    regional_forecast_low_c: float
    predicted_delta_c: float
    adjusted_low_c: float
    risk: str
    night: str
    forecast_high_c: float
    heat_risk: str


class FarmOut(BaseModel):
    id: int
    name: str
    lat: float
    lng: float
    elevation_m: float | None
    slope_deg: float | None
    aspect_deg: float | None
    nlcd_class: str | None
    frost_threshold_c: float
    heat_threshold_c: float
    crop: str | None
    alerts_enabled: bool

    class Config:
        from_attributes = True
