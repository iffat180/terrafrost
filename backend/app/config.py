import getpass
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


class Settings(BaseSettings):
    """Values come from environment variables or backend/.env (never committed)."""

    model_config = SettingsConfigDict(env_file=ENV_FILE, extra="ignore")

    database_url: str = f"postgresql://{getpass.getuser()}@localhost:5432/terrafrost"
    secret_key: str = "dev-secret-change-me"  # set a real one before deploying
    access_token_expire_minutes: int = 60 * 24 * 7
    frontend_origin: str = "http://localhost:5173"

    # nightly alerts
    scheduler_enabled: bool = True
    alert_hour: int = 18  # local time (America/New_York)

    # email (any SMTP provider); alerts are only recorded until this is set
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    alert_from_email: str = ""

    # SMS (Twilio, paid)
    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_from_number: str = ""

    # AI recommendations; a built-in rule list is used until this is set
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-opus-5-5"


settings = Settings()
