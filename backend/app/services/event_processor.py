"""
Event processing layer for detecting race incidents and anomalies.
"""
import uuid
from datetime import datetime
from typing import List, Optional, Callable
import asyncio

from ..models.telemetry import TelemetryData
from ..models.events import RaceEvent, EventType, EventSeverity


class EventProcessor:
    """Processes telemetry data to detect and generate race events."""
    
    def __init__(self):
        self.events: List[RaceEvent] = []
        self.event_callbacks: List[Callable] = []
        self.last_weather = None
        self.last_positions = {}
        
    def register_callback(self, callback: Callable):
        """Register a callback to be notified of new events."""
        self.event_callbacks.append(callback)
    
    async def _notify_callbacks(self, event: RaceEvent):
        """Notify all registered callbacks of a new event."""
        for callback in self.event_callbacks:
            try:
                if asyncio.iscoroutinefunction(callback):
                    await callback(event)
                else:
                    callback(event)
            except Exception as e:
                print(f"Error in event callback: {e}")
    
    def _create_event(
        self,
        event_type: EventType,
        severity: EventSeverity,
        telemetry: TelemetryData,
        title: str,
        description: str,
        metrics: dict,
        suggested_actions: List[str],
        requires_action: bool = False
    ) -> RaceEvent:
        """Create a new race event."""
        event = RaceEvent(
            event_id=f"evt_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}",
            event_type=event_type,
            severity=severity,
            driver_id=telemetry.driver_id,
            team=telemetry.team,
            current_lap=telemetry.current_lap,
            title=title,
            description=description,
            metrics=metrics,
            requires_action=requires_action,
            suggested_actions=suggested_actions
        )
        return event
    
    async def _check_tire_wear(self, telemetry: TelemetryData) -> Optional[RaceEvent]:
        """Check for critical tire wear."""
        avg_wear = telemetry.average_tire_wear
        
        if avg_wear > 85:
            severity = EventSeverity.CRITICAL
            title = "Critical Tire Wear Detected"
            description = f"Average tire wear at {avg_wear:.1f}%, immediate action required"
            requires_action = True
        elif avg_wear > 80:
            severity = EventSeverity.HIGH
            title = "High Tire Wear Detected"
            description = f"Average tire wear at {avg_wear:.1f}%, approaching critical threshold"
            requires_action = True
        elif avg_wear > 70:
            severity = EventSeverity.MEDIUM
            title = "Elevated Tire Wear"
            description = f"Average tire wear at {avg_wear:.1f}%, monitor closely"
            requires_action = False
        else:
            return None
        
        event = self._create_event(
            event_type=EventType.TIRE_WEAR_HIGH,
            severity=severity,
            telemetry=telemetry,
            title=title,
            description=description,
            metrics={
                "average_tire_wear": avg_wear,
                "tire_age": telemetry.tire_age,
                "tire_compound": telemetry.tire_compound.value,
                "tire_wear_fl": telemetry.tire_wear_fl,
                "tire_wear_fr": telemetry.tire_wear_fr,
                "tire_wear_rl": telemetry.tire_wear_rl,
                "tire_wear_rr": telemetry.tire_wear_rr,
            },
            suggested_actions=[
                f"Consider pit stop within next {max(1, int((90 - avg_wear) / 2))} laps",
                "Switch to fresh tire compound",
                "Monitor tire temperatures closely",
                "Adjust driving style to preserve tires"
            ],
            requires_action=requires_action
        )
        
        return event
    
    async def _check_engine_temperature(self, telemetry: TelemetryData) -> Optional[RaceEvent]:
        """Check for engine overheating."""
        if telemetry.engine_temp > 108:
            severity = EventSeverity.CRITICAL
            title = "Critical Engine Overheating"
            description = f"Engine temperature at {telemetry.engine_temp:.1f}°C, risk of failure"
            requires_action = True
        elif telemetry.engine_temp > 105:
            severity = EventSeverity.HIGH
            title = "Engine Overheating Warning"
            description = f"Engine temperature at {telemetry.engine_temp:.1f}°C, exceeding safe limits"
            requires_action = True
        elif telemetry.engine_temp > 100:
            severity = EventSeverity.MEDIUM
            title = "Elevated Engine Temperature"
            description = f"Engine temperature at {telemetry.engine_temp:.1f}°C, monitor closely"
            requires_action = False
        else:
            return None
        
        event = self._create_event(
            event_type=EventType.ENGINE_OVERHEATING,
            severity=severity,
            telemetry=telemetry,
            title=title,
            description=description,
            metrics={
                "engine_temp": telemetry.engine_temp,
                "engine_rpm": telemetry.engine_rpm,
                "ambient_temp": telemetry.air_temp,
                "track_temp": telemetry.track_temp,
            },
            suggested_actions=[
                "Reduce engine mode to preserve cooling",
                "Increase cooling airflow",
                "Monitor oil pressure and temperatures",
                "Consider pit stop if temperature continues rising"
            ],
            requires_action=requires_action
        )
        
        return event
    
    async def _check_fuel_level(self, telemetry: TelemetryData) -> Optional[RaceEvent]:
        """Check for low fuel warnings."""
        estimated_laps = telemetry.estimated_laps_remaining
        laps_remaining = 50 - telemetry.current_lap  # Assuming 50 lap race
        
        if telemetry.fuel_remaining < 5:
            severity = EventSeverity.CRITICAL
            title = "Critical Fuel Level"
            description = f"Only {telemetry.fuel_remaining:.1f}kg fuel remaining"
            requires_action = True
        elif estimated_laps < laps_remaining - 2:
            severity = EventSeverity.HIGH
            title = "Insufficient Fuel Warning"
            description = f"Estimated {estimated_laps:.1f} laps remaining, need {laps_remaining} laps"
            requires_action = True
        elif estimated_laps < laps_remaining + 2:
            severity = EventSeverity.MEDIUM
            title = "Fuel Management Required"
            description = f"Fuel consumption needs optimization for race finish"
            requires_action = False
        else:
            return None
        
        event = self._create_event(
            event_type=EventType.LOW_FUEL,
            severity=severity,
            telemetry=telemetry,
            title=title,
            description=description,
            metrics={
                "fuel_remaining": telemetry.fuel_remaining,
                "fuel_consumption_rate": telemetry.fuel_consumption_rate,
                "estimated_laps_remaining": estimated_laps,
                "actual_laps_remaining": laps_remaining,
            },
            suggested_actions=[
                "Implement fuel-saving mode",
                "Reduce aggressive acceleration",
                "Optimize racing line for efficiency",
                "Consider strategic lift-and-coast"
            ],
            requires_action=requires_action
        )
        
        return event
    
    async def _check_weather_change(self, telemetry: TelemetryData) -> Optional[RaceEvent]:
        """Check for weather changes."""
        if self.last_weather is None:
            self.last_weather = telemetry.weather
            return None
        
        if telemetry.weather != self.last_weather:
            self.last_weather = telemetry.weather
            
            severity = EventSeverity.HIGH if telemetry.rain_probability > 70 else EventSeverity.MEDIUM
            
            event = self._create_event(
                event_type=EventType.WEATHER_CHANGE,
                severity=severity,
                telemetry=telemetry,
                title=f"Weather Change: {telemetry.weather.value.replace('_', ' ').title()}",
                description=f"Weather changed to {telemetry.weather.value}, rain probability {telemetry.rain_probability:.0f}%",
                metrics={
                    "weather": telemetry.weather.value,
                    "rain_probability": telemetry.rain_probability,
                    "track_temp": telemetry.track_temp,
                    "air_temp": telemetry.air_temp,
                },
                suggested_actions=[
                    "Assess tire strategy for conditions",
                    "Consider intermediate or wet tires if rain imminent",
                    "Adjust brake balance for wet conditions",
                    "Brief driver on changing grip levels"
                ],
                requires_action=telemetry.rain_probability > 70
            )
            
            return event
        
        return None
    
    async def _check_pit_stop_window(self, telemetry: TelemetryData) -> Optional[RaceEvent]:
        """Check for optimal pit stop windows."""
        # Pit stop window typically opens around lap 15-20 and 35-40
        if telemetry.tire_age >= 15 and telemetry.average_tire_wear > 60:
            event = self._create_event(
                event_type=EventType.PIT_STOP_WINDOW,
                severity=EventSeverity.MEDIUM,
                telemetry=telemetry,
                title="Pit Stop Window Open",
                description=f"Optimal pit stop window available, tire age {telemetry.tire_age} laps",
                metrics={
                    "tire_age": telemetry.tire_age,
                    "tire_wear": telemetry.average_tire_wear,
                    "fuel_remaining": telemetry.fuel_remaining,
                    "current_position": telemetry.position,
                },
                suggested_actions=[
                    "Evaluate pit stop timing vs competitors",
                    "Prepare pit crew for incoming car",
                    "Select optimal tire compound for remaining laps",
                    "Calculate undercut/overcut opportunities"
                ],
                requires_action=False
            )
            
            return event
        
        return None
    
    async def _check_speed_anomaly(self, telemetry: TelemetryData) -> Optional[RaceEvent]:
        """Check for unusual speed variations."""
        # Detect if speed is unusually low (potential issue)
        if telemetry.speed < 200 and not telemetry.safety_car and not telemetry.yellow_flag:
            event = self._create_event(
                event_type=EventType.SPEED_ANOMALY,
                severity=EventSeverity.HIGH,
                telemetry=telemetry,
                title="Speed Anomaly Detected",
                description=f"Unusually low speed of {telemetry.speed:.1f} km/h detected",
                metrics={
                    "speed": telemetry.speed,
                    "throttle": telemetry.throttle,
                    "brake": telemetry.brake,
                    "engine_rpm": telemetry.engine_rpm,
                },
                suggested_actions=[
                    "Check for mechanical issues",
                    "Verify driver communication",
                    "Assess potential damage",
                    "Consider pit stop for inspection"
                ],
                requires_action=True
            )
            
            return event
        
        return None
    
    async def process_telemetry(self, telemetry: TelemetryData) -> List[RaceEvent]:
        """Process telemetry data and detect events."""
        detected_events = []
        
        # Run all event checks
        checks = [
            self._check_tire_wear(telemetry),
            self._check_engine_temperature(telemetry),
            self._check_fuel_level(telemetry),
            self._check_weather_change(telemetry),
            self._check_pit_stop_window(telemetry),
            self._check_speed_anomaly(telemetry),
        ]
        
        # Gather all detected events
        for check in checks:
            event = await check
            if event:
                detected_events.append(event)
                self.events.append(event)
                await self._notify_callbacks(event)
        
        return detected_events
    
    def get_active_events(self, driver_id: Optional[str] = None) -> List[RaceEvent]:
        """Get all active (unresolved) events."""
        active = [e for e in self.events if not e.resolved]
        if driver_id:
            active = [e for e in active if e.driver_id == driver_id]
        return active
    
    def acknowledge_event(self, event_id: str) -> bool:
        """Mark an event as acknowledged."""
        for event in self.events:
            if event.event_id == event_id:
                event.acknowledged = True
                return True
        return False
    
    def resolve_event(self, event_id: str) -> bool:
        """Mark an event as resolved."""
        for event in self.events:
            if event.event_id == event_id:
                event.resolved = True
                event.resolved_at = datetime.utcnow()
                return True
        return False

# Made with Bob
