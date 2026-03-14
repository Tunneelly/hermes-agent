# src/config/settings.py
import os
import yaml
from typing import Dict, Any, Optional
from pydantic import BaseSettings, Field

class Settings(BaseSettings):
    """Application settings."""
    
    # Hermes Agent settings
    hermes_config_path: str = "hermes_config.yaml"
    model_provider: str = "nous-portal"
    model_name: str = "deepseek-v3.2"
    
    # Sensor settings
    sampling_rate_hz: float = 10.0
    simulation_mode: bool = True  # Set to False for real sensors
    
    # Physics thresholds
    oil_pressure_critical: float = 7.0  # psi
    oil_level_warning: float = 0.8  # 80% of total
    oil_quality_critical: float = 15.0  # OHI
    oil_quality_warning: float = 30.0  # OHI
    vibration_threshold: float = 0.5  # amplitude
    
    # ML settings
    anomaly_detection_confidence: float = 0.95
    retrain_interval_hours: int = 24
    
    # Action settings
    notification_enabled: bool = True
    emergency_shutdown_enabled: bool = True
    power_reduction_enabled: bool = True
    
    # Data storage
    data_retention_days: int = 90
    backup_interval_hours: int = 6
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
    
    @classmethod
    def from_yaml(cls, yaml_path: str) -> 'Settings':
        """Load settings from YAML file."""
        with open(yaml_path, 'r') as f:
            yaml_config = yaml.safe_load(f)
        
        # Merge with environment variables
        return cls(**{**yaml_config, **os.environ})
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert settings to dictionary."""
        return self.dict()
    
    def validate_thresholds(self):
        """Validate all thresholds are reasonable."""
        assert self.oil_pressure_critical > 0, "Oil pressure threshold must be positive"
        assert 0 < self.oil_level_w 1, "Oil level warning must be between 0 and 1"
        # Add more validations as needed

# Global settings instance
settings = Settings()
