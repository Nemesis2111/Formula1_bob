"""
Telemetry simulation engine for generating realistic F1 race data.
"""
import random
import asyncio
from datetime import datetime
from typing import Dict, List, Optional
import math

from ..models.telemetry import TelemetryData, TireCompound, WeatherCondition
from ..config import settings


class TelemetrySimulator:
    """Simulates realistic F1 telemetry data for race operations."""
    
    def __init__(self):
        self.current_lap = 0
        self.race_laps = settings.race_laps
        self.drivers = self._initialize_drivers()
        self.weather = WeatherCondition.CLEAR
        self.track_temp = 42.0
        self.air_temp = 28.0
        self.safety_car_active = False
        
    def _initialize_drivers(self) -> List[Dict]:
        """Initialize driver data with realistic F1 teams and drivers."""
        return [
            {"driver_id": "VER", "team": "Red Bull Racing", "position": 1, "base_lap_time": 87.2},
            {"driver_id": "PER", "team": "Red Bull Racing", "position": 2, "base_lap_time": 87.5},
            {"driver_id": "HAM", "team": "Mercedes", "position": 3, "base_lap_time": 87.8},
            {"driver_id": "RUS", "team": "Mercedes", "position": 4, "base_lap_time": 88.0},
            {"driver_id": "LEC", "team": "Ferrari", "position": 5, "base_lap_time": 88.1},
            {"driver_id": "SAI", "team": "Ferrari", "position": 6, "base_lap_time": 88.3},
            {"driver_id": "NOR", "team": "McLaren", "position": 7, "base_lap_time": 88.5},
            {"driver_id": "PIA", "team": "McLaren", "position": 8, "base_lap_time": 88.6},
            {"driver_id": "ALO", "team": "Aston Martin", "position": 9, "base_lap_time": 88.8},
            {"driver_id": "STR", "team": "Aston Martin", "position": 10, "base_lap_time": 89.0},
        ]
    
    def _calculate_tire_wear(self, tire_age: int, compound: TireCompound, lap: int) -> float:
        """Calculate realistic tire wear based on age and compound."""
        # Base wear rates per lap for different compounds
        wear_rates = {
            TireCompound.SOFT: 3.5,
            TireCompound.MEDIUM: 2.5,
            TireCompound.HARD: 1.8,
            TireCompound.INTERMEDIATE: 2.0,
            TireCompound.WET: 1.5,
        }
        
        base_wear = wear_rates[compound] * tire_age
        
        # Add progressive wear (tires degrade faster as they age)
        progressive_factor = 1 + (tire_age * 0.05)
        
        # Add random variation
        variation = random.uniform(-0.5, 0.5)
        
        total_wear = min(100.0, base_wear * progressive_factor + variation)
        return round(total_wear, 1)
    
    def _calculate_lap_time(self, driver: Dict, tire_wear: float, fuel_load: float) -> float:
        """Calculate lap time based on various factors."""
        base_time = driver["base_lap_time"]
        
        # Tire wear impact (0.01s per 1% wear)
        tire_impact = tire_wear * 0.01
        
        # Fuel load impact (0.03s per kg)
        fuel_impact = fuel_load * 0.03
        
        # Random variation
        variation = random.uniform(-0.3, 0.3)
        
        # Safety car impact
        if self.safety_car_active:
            return base_time + 20.0  # Much slower under safety car
        
        return round(base_time + tire_impact + fuel_impact + variation, 3)
    
    def _simulate_weather_change(self):
        """Simulate weather changes during the race."""
        if self.current_lap % 10 == 0:  # Check every 10 laps
            if random.random() < 0.15:  # 15% chance of weather change
                weather_options = [WeatherCondition.CLEAR, WeatherCondition.CLOUDY, 
                                 WeatherCondition.LIGHT_RAIN]
                self.weather = random.choice(weather_options)
                
                # Adjust temperatures based on weather
                if self.weather == WeatherCondition.LIGHT_RAIN:
                    self.track_temp = max(25.0, self.track_temp - random.uniform(5, 10))
                    self.air_temp = max(18.0, self.air_temp - random.uniform(3, 6))
    
    def _get_tire_compound_for_lap(self, lap: int, last_pit_lap: Optional[int]) -> TireCompound:
        """Determine tire compound based on race strategy."""
        if last_pit_lap is None:
            # Starting compound
            return TireCompound.MEDIUM
        
        # After pit stop, use different compound
        if lap - last_pit_lap < 15:
            return TireCompound.HARD
        return TireCompound.MEDIUM
    
    async def generate_telemetry(self, driver_id: str) -> TelemetryData:
        """Generate realistic telemetry data for a specific driver."""
        driver = next((d for d in self.drivers if d["driver_id"] == driver_id), None)
        if not driver:
            raise ValueError(f"Driver {driver_id} not found")
        
        # Simulate weather changes
        self._simulate_weather_change()
        
        # Calculate tire age and compound
        last_pit_lap = random.randint(0, max(1, self.current_lap - 15)) if self.current_lap > 15 else None
        tire_age = self.current_lap - (last_pit_lap or 0)
        tire_compound = self._get_tire_compound_for_lap(self.current_lap, last_pit_lap)
        
        # Calculate tire wear for each tire (with slight variations)
        base_wear = self._calculate_tire_wear(tire_age, tire_compound, self.current_lap)
        tire_wear_fl = base_wear + random.uniform(-2, 2)
        tire_wear_fr = base_wear + random.uniform(-2, 2)
        tire_wear_rl = base_wear + random.uniform(-1, 3)
        tire_wear_rr = base_wear + random.uniform(-1, 3)
        
        # Calculate fuel remaining
        fuel_per_lap = 1.8
        fuel_remaining = max(5.0, 110.0 - (self.current_lap * fuel_per_lap))
        
        # Calculate lap time
        avg_tire_wear = (tire_wear_fl + tire_wear_fr + tire_wear_rl + tire_wear_rr) / 4
        lap_time = self._calculate_lap_time(driver, avg_tire_wear, fuel_remaining)
        
        # Engine temperature (increases with laps, affected by weather)
        base_engine_temp = 95.0 + (self.current_lap * 0.15)
        if self.weather in [WeatherCondition.LIGHT_RAIN, WeatherCondition.HEAVY_RAIN]:
            base_engine_temp -= 5.0
        engine_temp = min(110.0, base_engine_temp + random.uniform(-2, 2))
        
        # Speed calculation
        base_speed = 310.0
        speed_variation = random.uniform(-20, 20)
        speed = max(50.0, base_speed + speed_variation)
        
        # Rain probability
        rain_prob = 10.0
        if self.weather == WeatherCondition.CLOUDY:
            rain_prob = 40.0
        elif self.weather == WeatherCondition.LIGHT_RAIN:
            rain_prob = 85.0
        
        # Tire temperatures (affected by weather and wear)
        base_tire_temp = 95.0
        if self.weather in [WeatherCondition.LIGHT_RAIN, WeatherCondition.HEAVY_RAIN]:
            base_tire_temp = 70.0
        
        telemetry = TelemetryData(
            driver_id=driver["driver_id"],
            team=driver["team"],
            current_lap=self.current_lap,
            position=driver["position"],
            lap_time=lap_time,
            sector_1_time=lap_time * 0.33,
            sector_2_time=lap_time * 0.35,
            sector_3_time=lap_time * 0.32,
            speed=speed,
            throttle=random.uniform(85, 100),
            brake=random.uniform(0, 15),
            drs_enabled=random.choice([True, False]),
            tire_compound=tire_compound,
            tire_age=tire_age,
            tire_wear_fl=tire_wear_fl,
            tire_wear_fr=tire_wear_fr,
            tire_wear_rl=tire_wear_rl,
            tire_wear_rr=tire_wear_rr,
            tire_temp_fl=base_tire_temp + random.uniform(-3, 3),
            tire_temp_fr=base_tire_temp + random.uniform(-3, 3),
            tire_temp_rl=base_tire_temp + random.uniform(-5, 2),
            tire_temp_rr=base_tire_temp + random.uniform(-5, 2),
            engine_temp=engine_temp,
            engine_rpm=random.randint(10000, 13000),
            fuel_remaining=fuel_remaining,
            fuel_consumption_rate=fuel_per_lap,
            ers_battery=random.uniform(60, 100),
            weather=self.weather,
            track_temp=self.track_temp,
            air_temp=self.air_temp,
            rain_probability=rain_prob,
            pit_stops=1 if last_pit_lap else 0,
            last_pit_lap=last_pit_lap,
            yellow_flag=random.random() < 0.05,
            safety_car=self.safety_car_active,
            virtual_safety_car=False,
        )
        
        return telemetry
    
    async def advance_lap(self):
        """Advance to the next lap."""
        self.current_lap += 1
        
        # Randomly activate/deactivate safety car
        if random.random() < 0.03:  # 3% chance per lap
            self.safety_car_active = not self.safety_car_active
    
    async def simulate_race(self, callback=None):
        """Simulate an entire race with continuous telemetry updates."""
        self.current_lap = 0
        
        while self.current_lap < self.race_laps:
            await self.advance_lap()
            
            # Generate telemetry for all drivers
            for driver in self.drivers:
                telemetry = await self.generate_telemetry(driver["driver_id"])
                
                if callback:
                    await callback(telemetry)
            
            # Wait for next update interval
            await asyncio.sleep(settings.telemetry_update_interval / settings.simulation_speed)
    
    def reset(self):
        """Reset the simulation to initial state."""
        self.current_lap = 0
        self.weather = WeatherCondition.CLEAR
        self.track_temp = 42.0
        self.air_temp = 28.0
        self.safety_car_active = False
        self.drivers = self._initialize_drivers()

# Made with Bob
