"""
Race event models for incident detection and alerting.
"""
from pydantic import BaseModel, Field
from enum import Enum
from datetime import datetime
from typing import Optional, Dict, Any


class EventType(str, Enum):
    """Types of race events that can be detected."""
    TIRE_WEAR_HIGH = "tire_wear_high"
    ENGINE_OVERHEATING = "engine_overheating"
    LOW_FUEL = "low_fuel"
    WEATHER_CHANGE = "weather_change"
    CRASH_RISK = "crash_risk"
    PIT_STOP_WINDOW = "pit_stop_window"
    SAFETY_CAR = "safety_car"
    YELLOW_FLAG = "yellow_flag"
    POSITION_CHANGE = "position_change"
    SPEED_ANOMALY = "speed_anomaly"
    DRS_AVAILABLE = "drs_available"
    STRATEGIC_OPPORTUNITY = "strategic_opportunity"


class EventSeverity(str, Enum):
    """Severity levels for race events."""
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RaceEvent(BaseModel):
    """Detected race event requiring attention or action."""
    
    # Event Identification
    event_id: str = Field(..., description="Unique event identifier")
    event_type: EventType = Field(..., description="Type of event")
    severity: EventSeverity = Field(..., description="Event severity level")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    # Context
    driver_id: str = Field(..., description="Driver associated with event")
    team: str = Field(..., description="Team name")
    current_lap: int = Field(..., description="Lap when event occurred")
    
    # Event Details
    title: str = Field(..., description="Event title")
    description: str = Field(..., description="Detailed event description")
    metrics: Dict[str, Any] = Field(default_factory=dict, description="Relevant metrics")
    
    # Status
    acknowledged: bool = Field(False, description="Event acknowledged by team")
    resolved: bool = Field(False, description="Event resolved")
    resolved_at: Optional[datetime] = Field(None, description="Resolution timestamp")
    
    # Actions
    requires_action: bool = Field(False, description="Requires immediate action")
    suggested_actions: list[str] = Field(default_factory=list, description="Suggested actions")
    workflow_triggered: bool = Field(False, description="Workflow triggered")
    workflow_id: Optional[str] = Field(None, description="Associated workflow ID")
    
    class Config:
        json_schema_extra = {
            "example": {
                "event_id": "evt_20240513_001",
                "event_type": "tire_wear_high",
                "severity": "high",
                "driver_id": "HAM",
                "team": "Mercedes",
                "current_lap": 28,
                "title": "High Tire Wear Detected",
                "description": "Average tire wear at 82.5%, exceeding critical threshold",
                "metrics": {
                    "average_tire_wear": 82.5,
                    "tire_age": 15,
                    "tire_compound": "medium"
                },
                "acknowledged": False,
                "resolved": False,
                "requires_action": True,
                "suggested_actions": [
                    "Consider pit stop within next 3 laps",
                    "Switch to hard compound tires",
                    "Monitor tire temperatures"
                ],
                "workflow_triggered": True,
                "workflow_id": "wf_pitstop_001"
            }
        }

# Made with Bob
