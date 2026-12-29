import os
from pathlib import Path


class Settings:
    def __init__(self, env_file: str = ".env") -> None:
        self._load_env_file(Path(env_file))
        self.database_url: str = os.getenv(
            "DATABASE_URL",
            "postgresql://postgres:postgres@localhost:5432/delivery",
        )
        self.connect_timeout: int = int(os.getenv("DB_CONNECT_TIMEOUT", "5"))
        self.base_price: float = float(os.getenv("DELIVERY_BASE_PRICE", "150.0"))
        self.price_per_kg: float = float(os.getenv("DELIVERY_PRICE_PER_KG", "40.0"))

    def _load_env_file(self, path: Path) -> None:
        if not path.exists():
            return
        for raw_line in path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            os.environ.setdefault(key, value)

    def masked_url(self) -> str:
        if "@" not in self.database_url:
            return self.database_url
        prefix, rest = self.database_url.split("@", 1)
        if ":" in prefix:
            scheme_user = prefix.rsplit(":", 1)[0]
            return f"{scheme_user}:***@{rest}"
        return self.database_url


settings = Settings()