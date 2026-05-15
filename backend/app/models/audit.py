"""
Audit logging models for governance and compliance.
"""
from pydantic import BaseModel, Field
from enum import Enum
from datetime import datetime
from typing import Optional, Dict, Any


class AuditAction(str, Enum):
    """Types of auditable actions."""
    WORKFLOW_CREATED = "workflow_created"
    WORKFLOW_APPROVED = "workflow_approved"
    WORKFLOW_REJECTED = "workflow_rejected"
    WORKFLOW_EXECUTED = "workflow_executed"
    WORKFLOW_COMPLETED = "workflow_completed"
    WORKFLOW_FAILED = "workflow_failed"
    AI_INSIGHT_GENERATED = "ai_insight_generated"
    AI_INSIGHT_ACKNOWLEDGED = "ai_insight_acknowledged"
    AI_INSIGHT_IMPLEMENTED = "ai_insight_implemented"
    EVENT_DETECTED = "event_detected"
    EVENT_ACKNOWLEDGED = "event_acknowledged"
    EVENT_RESOLVED = "event_resolved"
    MANUAL_OVERRIDE = "manual_override"
    SYSTEM_ALERT = "system_alert"
    USER_LOGIN = "user_login"
    USER_LOGOUT = "user_logout"
    CONFIGURATION_CHANGE = "configuration_change"


class AuditLog(BaseModel):
    """Immutable audit log entry for governance and compliance."""
    
    # Identification
    log_id: str = Field(..., description="Unique log identifier")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    # Action Details
    action: AuditAction = Field(..., description="Type of action performed")
    action_description: str = Field(..., description="Human-readable action description")
    
    # Actor
    actor_type: str = Field(..., description="Type of actor: user, system, ai")
    actor_id: str = Field(..., description="Actor identifier")
    actor_name: Optional[str] = Field(None, description="Actor display name")
    
    # Context
    driver_id: Optional[str] = Field(None, description="Associated driver")
    team: Optional[str] = Field(None, description="Associated team")
    lap_number: Optional[int] = Field(None, description="Lap number when action occurred")
    
    # Related Entities
    workflow_id: Optional[str] = Field(None, description="Related workflow ID")
    event_id: Optional[str] = Field(None, description="Related event ID")
    insight_id: Optional[str] = Field(None, description="Related insight ID")
    
    # Action Data
    before_state: Optional[Dict[str, Any]] = Field(None, description="State before action")
    after_state: Optional[Dict[str, Any]] = Field(None, description="State after action")
    action_data: Dict[str, Any] = Field(default_factory=dict, description="Action-specific data")
    
    # Result
    success: bool = Field(True, description="Action success status")
    error_message: Optional[str] = Field(None, description="Error message if failed")
    
    # Metadata
    ip_address: Optional[str] = Field(None, description="IP address of actor")
    user_agent: Optional[str] = Field(None, description="User agent string")
    session_id: Optional[str] = Field(None, description="Session identifier")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    class Config:
        json_schema_extra = {
            "example": {
                "log_id": "audit_20240513_001",
                "action": "workflow_approved",
                "action_description": "Pit stop workflow approved by race engineer",
                "actor_type": "user",
                "actor_id": "user_001",
                "actor_name": "John Smith",
                "driver_id": "HAM",
                "team": "Mercedes",
                "lap_number": 28,
                "workflow_id": "wf_pitstop_001",
                "event_id": "evt_20240513_001",
                "before_state": {
                    "workflow_status": "awaiting_approval"
                },
                "after_state": {
                    "workflow_status": "approved",
                    "approved_by": "user_001",
                    "approved_at": "2024-05-13T17:00:00Z"
                },
                "action_data": {
                    "approval_time_seconds": 45,
                    "approval_comment": "Approved - tire wear critical",
                    "ai_confidence": 0.92
                },
                "success": True,
                "ip_address": "192.168.1.100",
                "user_agent": "Mozilla/5.0...",
                "session_id": "sess_abc123",
                "metadata": {
                    "approval_method": "web_ui",
                    "notification_sent": True
                }
            }
        }

# Made with Bob
