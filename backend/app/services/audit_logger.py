"""
Audit logging service for governance and compliance tracking.
"""
import uuid
from datetime import datetime
from typing import List, Optional, Dict, Any

from ..models.audit import AuditLog, AuditAction
from ..models.workflows import Workflow
from ..models.events import RaceEvent
from ..models.insights import AIInsight


class AuditLogger:
    """Service for logging all actions for governance and compliance."""
    
    def __init__(self):
        self.logs: List[AuditLog] = []
        
    def _create_log(
        self,
        action: AuditAction,
        action_description: str,
        actor_type: str,
        actor_id: str,
        actor_name: Optional[str] = None,
        driver_id: Optional[str] = None,
        team: Optional[str] = None,
        lap_number: Optional[int] = None,
        workflow_id: Optional[str] = None,
        event_id: Optional[str] = None,
        insight_id: Optional[str] = None,
        before_state: Optional[Dict[str, Any]] = None,
        after_state: Optional[Dict[str, Any]] = None,
        action_data: Optional[Dict[str, Any]] = None,
        success: bool = True,
        error_message: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> AuditLog:
        """Create a new audit log entry."""
        log = AuditLog(
            log_id=f"audit_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}",
            action=action,
            action_description=action_description,
            actor_type=actor_type,
            actor_id=actor_id,
            actor_name=actor_name,
            driver_id=driver_id,
            team=team,
            lap_number=lap_number,
            workflow_id=workflow_id,
            event_id=event_id,
            insight_id=insight_id,
            before_state=before_state or {},
            after_state=after_state or {},
            action_data=action_data or {},
            success=success,
            error_message=error_message,
            metadata=metadata or {}
        )
        
        self.logs.append(log)
        return log
    
    def log_workflow_created(self, workflow: Workflow, creator_id: str = "system") -> AuditLog:
        """Log workflow creation."""
        return self._create_log(
            action=AuditAction.WORKFLOW_CREATED,
            action_description=f"Workflow '{workflow.workflow_name}' created for {workflow.driver_id}",
            actor_type="system",
            actor_id=creator_id,
            driver_id=workflow.driver_id,
            team=workflow.team,
            lap_number=workflow.current_lap,
            workflow_id=workflow.workflow_id,
            event_id=workflow.triggered_by_event,
            after_state={
                "workflow_id": workflow.workflow_id,
                "workflow_name": workflow.workflow_name,
                "action_type": workflow.action_type.value,
                "status": workflow.status.value,
                "requires_approval": workflow.requires_approval,
            },
            action_data={
                "priority": workflow.priority,
                "ai_confidence": workflow.confidence_score,
                "risk_assessment": workflow.risk_assessment,
            }
        )
    
    def log_workflow_approved(
        self,
        workflow: Workflow,
        approver_id: str,
        approver_name: Optional[str] = None,
        approval_comment: Optional[str] = None
    ) -> AuditLog:
        """Log workflow approval."""
        return self._create_log(
            action=AuditAction.WORKFLOW_APPROVED,
            action_description=f"Workflow '{workflow.workflow_name}' approved by {approver_name or approver_id}",
            actor_type="user",
            actor_id=approver_id,
            actor_name=approver_name,
            driver_id=workflow.driver_id,
            team=workflow.team,
            lap_number=workflow.current_lap,
            workflow_id=workflow.workflow_id,
            before_state={
                "status": "awaiting_approval"
            },
            after_state={
                "status": "approved",
                "approved_by": approver_id,
                "approved_at": workflow.approved_at.isoformat() if workflow.approved_at else None,
            },
            action_data={
                "approval_comment": approval_comment,
                "ai_confidence": workflow.confidence_score,
                "time_to_approve": (workflow.approved_at - workflow.approval_requested_at).total_seconds() if workflow.approved_at and workflow.approval_requested_at else None,
            }
        )
    
    def log_workflow_rejected(
        self,
        workflow: Workflow,
        rejector_id: str,
        rejector_name: Optional[str] = None,
        rejection_reason: Optional[str] = None
    ) -> AuditLog:
        """Log workflow rejection."""
        return self._create_log(
            action=AuditAction.WORKFLOW_REJECTED,
            action_description=f"Workflow '{workflow.workflow_name}' rejected by {rejector_name or rejector_id}",
            actor_type="user",
            actor_id=rejector_id,
            actor_name=rejector_name,
            driver_id=workflow.driver_id,
            team=workflow.team,
            lap_number=workflow.current_lap,
            workflow_id=workflow.workflow_id,
            before_state={
                "status": "awaiting_approval"
            },
            after_state={
                "status": "rejected",
                "rejection_reason": rejection_reason,
            },
            action_data={
                "rejection_reason": rejection_reason,
                "ai_confidence": workflow.confidence_score,
            }
        )
    
    def log_workflow_executed(self, workflow: Workflow) -> AuditLog:
        """Log workflow execution start."""
        return self._create_log(
            action=AuditAction.WORKFLOW_EXECUTED,
            action_description=f"Workflow '{workflow.workflow_name}' execution started",
            actor_type="system",
            actor_id="workflow_engine",
            driver_id=workflow.driver_id,
            team=workflow.team,
            lap_number=workflow.current_lap,
            workflow_id=workflow.workflow_id,
            before_state={
                "status": workflow.status.value
            },
            after_state={
                "status": "in_progress",
                "started_at": workflow.started_at.isoformat() if workflow.started_at else None,
            },
            action_data={
                "execution_plan": workflow.execution_plan,
                "steps_count": len(workflow.steps),
            }
        )
    
    def log_workflow_completed(self, workflow: Workflow) -> AuditLog:
        """Log workflow completion."""
        return self._create_log(
            action=AuditAction.WORKFLOW_COMPLETED,
            action_description=f"Workflow '{workflow.workflow_name}' completed successfully",
            actor_type="system",
            actor_id="workflow_engine",
            driver_id=workflow.driver_id,
            team=workflow.team,
            lap_number=workflow.current_lap,
            workflow_id=workflow.workflow_id,
            before_state={
                "status": "in_progress"
            },
            after_state={
                "status": "completed",
                "completed_at": workflow.completed_at.isoformat() if workflow.completed_at else None,
            },
            action_data={
                "execution_result": workflow.execution_result,
                "completion_percentage": workflow.completion_percentage,
                "execution_time": (workflow.completed_at - workflow.started_at).total_seconds() if workflow.completed_at and workflow.started_at else None,
            }
        )
    
    def log_workflow_failed(self, workflow: Workflow, error: str) -> AuditLog:
        """Log workflow failure."""
        return self._create_log(
            action=AuditAction.WORKFLOW_FAILED,
            action_description=f"Workflow '{workflow.workflow_name}' failed",
            actor_type="system",
            actor_id="workflow_engine",
            driver_id=workflow.driver_id,
            team=workflow.team,
            lap_number=workflow.current_lap,
            workflow_id=workflow.workflow_id,
            before_state={
                "status": "in_progress"
            },
            after_state={
                "status": "failed",
                "error_message": error,
            },
            action_data={
                "error": error,
            },
            success=False,
            error_message=error
        )
    
    def log_ai_insight_generated(self, insight: AIInsight) -> AuditLog:
        """Log AI insight generation."""
        return self._create_log(
            action=AuditAction.AI_INSIGHT_GENERATED,
            action_description=f"AI insight generated: {insight.title}",
            actor_type="ai",
            actor_id="bob_ai",
            actor_name="IBM Bob",
            driver_id=insight.driver_id,
            team=insight.team,
            lap_number=insight.current_lap,
            insight_id=insight.insight_id,
            after_state={
                "insight_id": insight.insight_id,
                "recommendation_type": insight.recommendation_type.value,
                "confidence_score": insight.confidence_score,
                "risk_level": insight.risk_level,
            },
            action_data={
                "title": insight.title,
                "summary": insight.summary,
                "confidence_score": insight.confidence_score,
                "risk_level": insight.risk_level,
                "urgency": insight.urgency,
                "processing_time": insight.bob_processing_time,
                "model_version": insight.bob_model_version,
            }
        )
    
    def log_ai_insight_acknowledged(
        self,
        insight: AIInsight,
        acknowledger_id: str,
        acknowledger_name: Optional[str] = None
    ) -> AuditLog:
        """Log AI insight acknowledgment."""
        return self._create_log(
            action=AuditAction.AI_INSIGHT_ACKNOWLEDGED,
            action_description=f"AI insight acknowledged: {insight.title}",
            actor_type="user",
            actor_id=acknowledger_id,
            actor_name=acknowledger_name,
            driver_id=insight.driver_id,
            team=insight.team,
            lap_number=insight.current_lap,
            insight_id=insight.insight_id,
            before_state={
                "acknowledged": False
            },
            after_state={
                "acknowledged": True
            },
            action_data={
                "confidence_score": insight.confidence_score,
                "recommendation_type": insight.recommendation_type.value,
            }
        )
    
    def log_ai_insight_implemented(
        self,
        insight: AIInsight,
        implementer_id: str,
        implementer_name: Optional[str] = None,
        outcome: Optional[str] = None
    ) -> AuditLog:
        """Log AI insight implementation."""
        return self._create_log(
            action=AuditAction.AI_INSIGHT_IMPLEMENTED,
            action_description=f"AI insight implemented: {insight.title}",
            actor_type="user",
            actor_id=implementer_id,
            actor_name=implementer_name,
            driver_id=insight.driver_id,
            team=insight.team,
            lap_number=insight.current_lap,
            insight_id=insight.insight_id,
            before_state={
                "implemented": False
            },
            after_state={
                "implemented": True,
                "implemented_at": insight.implemented_at.isoformat() if insight.implemented_at else None,
                "outcome": outcome,
            },
            action_data={
                "outcome": outcome,
                "confidence_score": insight.confidence_score,
                "recommendation_type": insight.recommendation_type.value,
            }
        )
    
    def log_event_detected(self, event: RaceEvent) -> AuditLog:
        """Log race event detection."""
        return self._create_log(
            action=AuditAction.EVENT_DETECTED,
            action_description=f"Event detected: {event.title}",
            actor_type="system",
            actor_id="event_processor",
            driver_id=event.driver_id,
            team=event.team,
            lap_number=event.current_lap,
            event_id=event.event_id,
            after_state={
                "event_id": event.event_id,
                "event_type": event.event_type.value,
                "severity": event.severity.value,
                "requires_action": event.requires_action,
            },
            action_data={
                "title": event.title,
                "description": event.description,
                "severity": event.severity.value,
                "metrics": event.metrics,
                "suggested_actions": event.suggested_actions,
            }
        )
    
    def log_event_acknowledged(
        self,
        event: RaceEvent,
        acknowledger_id: str,
        acknowledger_name: Optional[str] = None
    ) -> AuditLog:
        """Log event acknowledgment."""
        return self._create_log(
            action=AuditAction.EVENT_ACKNOWLEDGED,
            action_description=f"Event acknowledged: {event.title}",
            actor_type="user",
            actor_id=acknowledger_id,
            actor_name=acknowledger_name,
            driver_id=event.driver_id,
            team=event.team,
            lap_number=event.current_lap,
            event_id=event.event_id,
            before_state={
                "acknowledged": False
            },
            after_state={
                "acknowledged": True
            }
        )
    
    def log_event_resolved(
        self,
        event: RaceEvent,
        resolver_id: str,
        resolver_name: Optional[str] = None
    ) -> AuditLog:
        """Log event resolution."""
        return self._create_log(
            action=AuditAction.EVENT_RESOLVED,
            action_description=f"Event resolved: {event.title}",
            actor_type="user",
            actor_id=resolver_id,
            actor_name=resolver_name,
            driver_id=event.driver_id,
            team=event.team,
            lap_number=event.current_lap,
            event_id=event.event_id,
            before_state={
                "resolved": False
            },
            after_state={
                "resolved": True,
                "resolved_at": event.resolved_at.isoformat() if event.resolved_at else None,
            }
        )
    
    def get_logs(
        self,
        driver_id: Optional[str] = None,
        action: Optional[AuditAction] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100
    ) -> List[AuditLog]:
        """Retrieve audit logs with optional filters."""
        filtered_logs = self.logs
        
        if driver_id:
            filtered_logs = [log for log in filtered_logs if log.driver_id == driver_id]
        
        if action:
            filtered_logs = [log for log in filtered_logs if log.action == action]
        
        if start_time:
            filtered_logs = [log for log in filtered_logs if log.timestamp >= start_time]
        
        if end_time:
            filtered_logs = [log for log in filtered_logs if log.timestamp <= end_time]
        
        # Sort by timestamp descending (most recent first)
        filtered_logs.sort(key=lambda x: x.timestamp, reverse=True)
        
        return filtered_logs[:limit]
    
    def get_workflow_audit_trail(self, workflow_id: str) -> List[AuditLog]:
        """Get complete audit trail for a specific workflow."""
        return [log for log in self.logs if log.workflow_id == workflow_id]
    
    def get_driver_audit_trail(self, driver_id: str) -> List[AuditLog]:
        """Get complete audit trail for a specific driver."""
        return [log for log in self.logs if log.driver_id == driver_id]
    
    def get_recent_logs(self, limit: int = 50) -> List[AuditLog]:
        """Get most recent audit logs."""
        sorted_logs = sorted(self.logs, key=lambda x: x.timestamp, reverse=True)
        return sorted_logs[:limit]

# Made with Bob
