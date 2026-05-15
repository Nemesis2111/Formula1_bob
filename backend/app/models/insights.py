"""
AI insights models for IBM Bob integration.
"""
from pydantic import BaseModel, Field
from enum import Enum
from datetime import datetime
from typing import Optional, Dict, Any, List


class RecommendationType(str, Enum):
    """Types of AI recommendations."""
    STRATEGY = "strategy"
    PIT_STOP = "pit_stop"
    TIRE_MANAGEMENT = "tire_management"
    FUEL_MANAGEMENT = "fuel_management"
    RISK_MITIGATION = "risk_mitigation"
    PERFORMANCE_OPTIMIZATION = "performance_optimization"
    WEATHER_ADAPTATION = "weather_adaptation"
    INCIDENT_RESPONSE = "incident_response"


class AIInsight(BaseModel):
    """AI-generated insight from IBM Bob."""
    
    # Identification
    insight_id: str = Field(..., description="Unique insight identifier")
    recommendation_type: RecommendationType = Field(..., description="Type of recommendation")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    # Context
    driver_id: str = Field(..., description="Driver identifier")
    team: str = Field(..., description="Team name")
    current_lap: int = Field(..., description="Current lap number")
    
    # Recommendation
    title: str = Field(..., description="Insight title")
    summary: str = Field(..., description="Brief summary")
    detailed_analysis: str = Field(..., description="Detailed AI analysis")
    recommended_actions: List[str] = Field(default_factory=list, description="Recommended actions")
    
    # Confidence & Risk
    confidence_score: float = Field(..., ge=0, le=1, description="AI confidence (0-1)")
    risk_level: str = Field(..., description="Risk level: low, medium, high, critical")
    expected_benefit: Optional[str] = Field(None, description="Expected benefit description")
    potential_risks: List[str] = Field(default_factory=list, description="Potential risks")
    
    # Data & Reasoning
    supporting_data: Dict[str, Any] = Field(default_factory=dict, description="Supporting metrics")
    reasoning: str = Field(..., description="AI reasoning explanation")
    alternative_options: List[Dict[str, Any]] = Field(default_factory=list, description="Alternative strategies")
    
    # Timing
    urgency: str = Field("medium", description="Urgency: low, medium, high, immediate")
    recommended_timing: Optional[str] = Field(None, description="When to execute")
    time_window: Optional[int] = Field(None, description="Time window in laps")
    
    # Status
    acknowledged: bool = Field(False, description="Acknowledged by team")
    implemented: bool = Field(False, description="Recommendation implemented")
    implemented_at: Optional[datetime] = Field(None, description="Implementation timestamp")
    outcome: Optional[str] = Field(None, description="Outcome after implementation")
    
    # Bob Integration
    bob_model_version: str = Field("1.0", description="Bob model version")
    bob_processing_time: float = Field(..., description="Processing time in seconds")
    
    class Config:
        json_schema_extra = {
            "example": {
                "insight_id": "insight_20240513_001",
                "recommendation_type": "pit_stop",
                "driver_id": "HAM",
                "team": "Mercedes",
                "current_lap": 28,
                "title": "Optimal Pit Stop Window Identified",
                "summary": "AI analysis suggests pit stop on lap 29-31 for optimal race outcome",
                "detailed_analysis": "Based on current tire degradation rate (2.8% per lap), fuel consumption (1.8 kg/lap), and competitor strategies, executing a pit stop within the next 3 laps maximizes race position potential. Current tire wear at 82.5% indicates performance cliff approaching. Weather forecast shows stable conditions for next 15 laps.",
                "recommended_actions": [
                    "Execute pit stop on lap 29",
                    "Switch to hard compound tires",
                    "Fuel for remaining 22 laps",
                    "Target 2.2 second pit stop time"
                ],
                "confidence_score": 0.92,
                "risk_level": "medium",
                "expected_benefit": "Maintain P3 position, gain 0.5s per lap on fresh tires",
                "potential_risks": [
                    "May lose 1-2 positions during pit stop",
                    "Traffic on out-lap could cost 2-3 seconds"
                ],
                "supporting_data": {
                    "current_tire_wear": 82.5,
                    "tire_age": 15,
                    "fuel_remaining": 45.3,
                    "laps_remaining": 22,
                    "gap_to_p4": 8.2,
                    "gap_to_p2": 12.5
                },
                "reasoning": "Tire degradation model predicts performance drop of 0.8s per lap after lap 30. Competitors on similar strategies likely to pit laps 30-32. Early pit stop provides undercut opportunity and ensures fresh tire advantage for final stint.",
                "alternative_options": [
                    {
                        "option": "Extend to lap 32",
                        "confidence": 0.75,
                        "pros": ["Longer first stint", "Later pit window"],
                        "cons": ["Higher tire wear risk", "Lose undercut opportunity"]
                    }
                ],
                "urgency": "high",
                "recommended_timing": "Lap 29",
                "time_window": 3,
                "acknowledged": False,
                "implemented": False,
                "bob_model_version": "1.0",
                "bob_processing_time": 0.234
            }
        }

# Made with Bob
