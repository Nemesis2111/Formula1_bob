"""
Telemetry data models for F1 race operations.
"""
from pydantic import BaseModel, Field
from enum import Enum
from datetime import datetime
from typing import Optional


class TireCompound(str, Enum):
    """F1 tire compound types."""
    SOFT = "soft"
    MEDIUM = "medium"
    HARD = "hard"
    INTERMEDIATE = "intermediate"
    WET = "wet"


class WeatherCondition(str, Enum):
    """Weather conditions during the race."""
    CLEAR = "clear"
    CLOUDY = "cloudy"
    LIGHT_RAIN = "light_rain"
    HEAVY_RAIN = "heavy_rain"


class TelemetryData(BaseModel):
    """Real-time telemetry data from the race car."""
    
    # Identifiers
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    driver_id: str = Field(..., description="Driver identifier")
    team: str = Field(..., description="Team name")
    
    # Race Position
    current_lap: int = Field(..., ge=0, description="Current lap number")
    position: int = Field(..., ge=1, le=20, description="Current race position")
    lap_time: float = Field(..., gt=0, description="Last lap time in seconds")
    sector_1_time: Optional[float] = Field(None, description="Sector 1 time")
    sector_2_time: Optional[float] = Field(None, description="Sector 2 time")
    sector_3_time: Optional[float] = Field(None, description="Sector 3 time")
    
    # Speed & Performance
    speed: float = Field(..., ge=0, le=400, description="Current speed in km/h")
    throttle: float = Field(..., ge=0, le=100, description="Throttle percentage")
    brake: float = Field(..., ge=0, le=100, description="Brake pressure percentage")
    drs_enabled: bool = Field(False, description="DRS activation status")
    
    # Tires
    tire_compound: TireCompound = Field(..., description="Current tire compound")
    tire_age: int = Field(..., ge=0, description="Tire age in laps")
    tire_wear_fl: float = Field(..., ge=0, le=100, description="Front left tire wear %")
    tire_wear_fr: float = Field(..., ge=0, le=100, description="Front right tire wear %")
    tire_wear_rl: float = Field(..., ge=0, le=100, description="Rear left tire wear %")
    tire_wear_rr: float = Field(..., ge=0, le=100, description="Rear right tire wear %")
    tire_temp_fl: float = Field(..., description="Front left tire temp °C")
    tire_temp_fr: float = Field(..., description="Front right tire temp °C")
    tire_temp_rl: float = Field(..., description="Rear left tire temp °C")
    tire_temp_rr: float = Field(..., description="Rear right tire temp °C")
    
    # Engine & Fuel
    engine_temp: float = Field(..., ge=0, le=150, description="Engine temperature °C")
    engine_rpm: int = Field(..., ge=0, le=15000, description="Engine RPM")
    fuel_remaining: float = Field(..., ge=0, le=110, description="Fuel remaining in kg")
    fuel_consumption_rate: float = Field(..., description="Fuel consumption kg/lap")
    ers_battery: float = Field(..., ge=0, le=100, description="ERS battery level %")
    
    # Weather
    weather: WeatherCondition = Field(..., description="Current weather condition")
    track_temp: float = Field(..., description="Track temperature °C")
    air_temp: float = Field(..., description="Air temperature °C")
    rain_probability: float = Field(..., ge=0, le=100, description="Rain probability %")
    
    # Pit Stop
    pit_stops: int = Field(0, ge=0, description="Number of pit stops completed")
    last_pit_lap: Optional[int] = Field(None, description="Lap of last pit stop")
    
    # Flags & Status
    yellow_flag: bool = Field(False, description="Yellow flag status")
    safety_car: bool = Field(False, description="Safety car deployed")
    virtual_safety_car: bool = Field(False, description="Virtual safety car")
    
    class Config:
        json_schema_extra = {
            "example": {
                "driver_id": "HAM",
                "team": "Mercedes",
                "current_lap": 25,
                "position": 3,
                "lap_time": 87.543,
                "speed": 312.5,
                "throttle": 98.5,
                "brake": 0.0,
                "drs_enabled": True,
                "tire_compound": "medium",
                "tire_age": 12,
                "tire_wear_fl": 45.2,
                "tire_wear_fr": 46.8,
                "tire_wear_rl": 43.1,
                "tire_wear_rr": 44.5,
                "tire_temp_fl": 95.3,
                "tire_temp_fr": 96.1,
                "tire_temp_rl": 92.7,
                "tire_temp_rr": 93.4,
                "engine_temp": 98.5,
                "engine_rpm": 12500,
                "fuel_remaining": 45.3,
                "fuel_consumption_rate": 1.8,
                "ers_battery": 78.5,
                "weather": "clear",
                "track_temp": 42.5,
                "air_temp": 28.3,
                "rain_probability": 15.0,
                "pit_stops": 1,
                "last_pit_lap": 18,
                "yellow_flag": False,
                "safety_car": False,
                "virtual_safety_car": False
            }
        }
    
    @property
    def average_tire_wear(self) -> float:
        """Calculate average tire wear across all four tires."""
        return (self.tire_wear_fl + self.tire_wear_fr + 
                self.tire_wear_rl + self.tire_wear_rr) / 4
    
    @property
    def average_tire_temp(self) -> float:
        """Calculate average tire temperature."""
        return (self.tire_temp_fl + self.tire_temp_fr + 
                self.tire_temp_rl + self.tire_temp_rr) / 4
    
    @property
    def is_critical_tire_wear(self) -> bool:
        """Check if tire wear is at critical levels (>80%)."""
        return self.average_tire_wear > 80.0
    
    @property
    def is_engine_overheating(self) -> bool:
        """Check if engine is overheating (>105°C)."""
        return self.engine_temp > 105.0
    
    @property
    def is_low_fuel(self) -> bool:
        """Check if fuel is running low (<10kg)."""
        return self.fuel_remaining < 10.0
    
    @property
    def estimated_laps_remaining(self) -> float:
        """Estimate remaining laps based on fuel."""
        if self.fuel_consumption_rate > 0:
            return self.fuel_remaining / self.fuel_consumption_rate
        return 0.0

# Made with Bob
