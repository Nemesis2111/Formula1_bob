"""
Workflow models for ICA orchestration and human-in-the-loop approvals.
"""
from pydantic import BaseModel, Field
from enum import Enum
from datetime import datetime
from typing import Optional, Dict, Any, List


class WorkflowStatus(str, Enum):
    """Workflow execution status."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    AWAITING_APPROVAL = "awaiting_approval"
    APPROVED = "approved"
    REJECTED = "rejected"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class WorkflowAction(str, Enum):
    """Types of workflow actions."""
    PIT_STOP = "pit_stop"
    TIRE_CHANGE = "tire_change"
    STRATEGY_ADJUSTMENT = "strategy_adjustment"
    INCIDENT_RESPONSE = "incident_response"
    WEATHER_RESPONSE = "weather_response"
    FUEL_MANAGEMENT = "fuel_management"
    ENGINE_MODE_CHANGE = "engine_mode_change"
    TEAM_NOTIFICATION = "team_notification"


class WorkflowStep(BaseModel):
    """Individual step in a workflow."""
    step_id: str = Field(..., description="Step identifier")
    step_name: str = Field(..., description="Step name")
    description: str = Field(..., description="Step description")
    status: WorkflowStatus = Field(WorkflowStatus.PENDING, description="Step status")
    started_at: Optional[datetime] = Field(None, description="Step start time")
    completed_at: Optional[datetime] = Field(None, description="Step completion time")
    result: Optional[Dict[str, Any]] = Field(None, description="Step execution result")
    error: Optional[str] = Field(None, description="Error message if failed")


class Workflow(BaseModel):
    """ICA workflow for orchestrating race operations."""
    
    # Workflow Identification
    workflow_id: str = Field(..., description="Unique workflow identifier")
    workflow_name: str = Field(..., description="Workflow name")
    action_type: WorkflowAction = Field(..., description="Type of action")
    
    # Status & Timing
    status: WorkflowStatus = Field(WorkflowStatus.PENDING, description="Current status")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = Field(None, description="Workflow start time")
    completed_at: Optional[datetime] = Field(None, description="Workflow completion time")
    
    # Context
    driver_id: str = Field(..., description="Driver identifier")
    team: str = Field(..., description="Team name")
    current_lap: int = Field(..., description="Current lap number")
    triggered_by_event: Optional[str] = Field(None, description="Event that triggered workflow")
    
    # Workflow Details
    description: str = Field(..., description="Workflow description")
    priority: int = Field(1, ge=1, le=5, description="Priority level (1=highest)")
    steps: List[WorkflowStep] = Field(default_factory=list, description="Workflow steps")
    
    # Approval
    requires_approval: bool = Field(False, description="Requires human approval")
    approval_requested_at: Optional[datetime] = Field(None, description="Approval request time")
    approval_timeout: int = Field(300, description="Approval timeout in seconds")
    approved_by: Optional[str] = Field(None, description="Approver identifier")
    approved_at: Optional[datetime] = Field(None, description="Approval timestamp")
    rejection_reason: Optional[str] = Field(None, description="Rejection reason")
    
    # AI Insights
    ai_recommendation: Optional[str] = Field(None, description="AI-generated recommendation")
    confidence_score: Optional[float] = Field(None, ge=0, le=1, description="AI confidence")
    risk_assessment: Optional[str] = Field(None, description="Risk assessment")
    
    # Execution
    execution_plan: Dict[str, Any] = Field(default_factory=dict, description="Execution details")
    execution_result: Optional[Dict[str, Any]] = Field(None, description="Execution result")
    error_message: Optional[str] = Field(None, description="Error message if failed")
    
    # Metadata
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    class Config:
        json_schema_extra = {
            "example": {
                "workflow_id": "wf_pitstop_001",
                "workflow_name": "Emergency Pit Stop",
                "action_type": "pit_stop",
                "status": "awaiting_approval",
                "driver_id": "HAM",
                "team": "Mercedes",
                "current_lap": 28,
                "triggered_by_event": "evt_20240513_001",
                "description": "Execute pit stop due to critical tire wear",
                "priority": 1,
                "steps": [
                    {
                        "step_id": "step_1",
                        "step_name": "Notify Pit Crew",
                        "description": "Alert pit crew to prepare for incoming car",
                        "status": "completed"
                    },
                    {
                        "step_id": "step_2",
                        "step_name": "Execute Pit Stop",
                        "description": "Perform tire change and adjustments",
                        "status": "pending"
                    }
                ],
                "requires_approval": True,
                "approval_timeout": 300,
                "ai_recommendation": "Recommend pit stop on lap 29, switch to hard compound tires",
                "confidence_score": 0.92,
                "risk_assessment": "Medium risk - tire degradation critical but track position favorable",
                "execution_plan": {
                    "target_lap": 29,
                    "new_tire_compound": "hard",
                    "estimated_pit_time": 2.3,
                    "expected_position_loss": 2
                }
            }
        }
    
    @property
    def is_expired(self) -> bool:
        """Check if approval request has expired."""
        if not self.requires_approval or not self.approval_requested_at:
            return False
        elapsed = (datetime.utcnow() - self.approval_requested_at).total_seconds()
        return elapsed > self.approval_timeout
    
    @property
    def completion_percentage(self) -> float:
        """Calculate workflow completion percentage."""
        if not self.steps:
            return 0.0
        completed = sum(1 for step in self.steps if step.status == WorkflowStatus.COMPLETED)
        return (completed / len(self.steps)) * 100

# Made with Bob
