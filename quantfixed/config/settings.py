"""
Configuration settings for QuantFixed.
"""
from dataclasses import dataclass
from typing import Optional


@dataclass
class DatabaseSettings:
    """Database configuration."""
    host: str = "localhost"
    port: int = 5432
    database: str = "quantfixed"
    username: str = "postgres"
    password: str = ""
    
    @property
    def connection_string(self) -> str:
        return f"postgresql://{self.username}:{self.password}@{self.host}:{self.port}/{self.database}"


@dataclass
class QuantFixedSettings:
    """Main QuantFixed settings."""
    database: DatabaseSettings = DatabaseSettings()
    default_calendar: str = "USD"
    default_settlement_days: int = 2
    default_currency: str = "USD"
    log_level: str = "INFO"
    
    # Risk parameters
    dv01_bump_size: float = 0.0001  # 1 bp
    convexity_bump_size: float = 0.0002  # 2 bp


# Global settings instance
settings = QuantFixedSettings()