from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    database_url: str | None = os.getenv("DATABASE_URL")
    use_database: bool = os.getenv("TPATH_USE_DATABASE", "false").lower() == "true"
    overpass_url: str = os.getenv("OVERPASS_URL", "https://overpass-api.de/api/interpreter")


settings = Settings()
