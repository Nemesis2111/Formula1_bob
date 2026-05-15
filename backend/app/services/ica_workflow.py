"""
ICA workflow orchestration service for coordinating race operations.
"""
import uuid
from datetime import datetime
from typing import List, Optional, Dict, Any, Callable
import asyncio

from ..models.workflows import Workflow, WorkflowStatus, WorkflowAction, WorkflowStep
from ..models.events import RaceEvent
from ..models.telemetry import TelemetryData


class ICAWorkflowOrchestrator:
    """Orchestrates ICA workflows for race operations."""
    
    def __init__(self):
        self.workflows: List[Workflow] = []
        self.workflow_callbacks: List[Callable] = []
        
    def register_callback(self, callback: Callable):
        """Register a callback to be notified of workflow updates."""
        self.workflow_callbacks.append(callback)
    
    async def _notify_callbacks(self, workflow: Workflow):
        """Notify all registered callbacks of workflow updates."""
        for callback in self.workflow_callbacks:
            try:
                if asyncio.iscoroutinefunction(callback):
                    await callback(workflow)
                else:
                    callback(workflow)
            except Exception as e:
                print(f"Error in workflow callback: {e}")
    
    def _create_pit_stop_workflow(
        self,
        event: RaceEvent,
        telemetry: TelemetryData,
        ai_recommendation: Optional[str] = None,
        confidence_score: Optional[float] = None
    ) -> Workflow:
        """Create a pit stop workflow."""
        workflow = Workflow(
            workflow_id=f"wf_pitstop_{uuid.uuid4().hex[:8]}",
            workflow_name="Pit Stop Execution",
            action_type=WorkflowAction.PIT_STOP,
            driver_id=telemetry.driver_id,
            team=telemetry.team,
            current_lap=telemetry.current_lap,
            triggered_by_event=event.event_id,
            description=f"Execute pit stop for {telemetry.driver_id} due to {event.title}",
            priority=1 if event.severity.value in ["critical", "high"] else 2,
            requires_approval=True,
            ai_recommendation=ai_recommendation,
            confidence_score=confidence_score,
            risk_assessment=self._assess_pit_stop_risk(telemetry),
            execution_plan={
                "target_lap": telemetry.current_lap + 1,
                "current_tire_compound": telemetry.tire_compound.value,
                "recommended_tire_compound": "hard" if telemetry.tire_compound.value != "hard" else "medium",
                "estimated_pit_time": 2.3,
                "current_position": telemetry.position,
                "expected_position_after_pit": min(20, telemetry.position + 2),
                "tire_wear": telemetry.average_tire_wear,
                "fuel_to_add": max(0, 110 - telemetry.fuel_remaining - 10),
            },
            steps=[
                WorkflowStep(
                    step_id="step_1",
                    step_name="Notify Pit Crew",
                    description="Alert pit crew to prepare for incoming car",
                    status=WorkflowStatus.PENDING
                ),
                WorkflowStep(
                    step_id="step_2",
                    step_name="Radio Driver",
                    description="Inform driver of pit stop decision",
                    status=WorkflowStatus.PENDING
                ),
                WorkflowStep(
                    step_id="step_3",
                    step_name="Prepare Equipment",
                    description="Ready tires, fuel, and tools",
                    status=WorkflowStatus.PENDING
                ),
                WorkflowStep(
                    step_id="step_4",
                    step_name="Execute Pit Stop",
                    description="Perform tire change and refueling",
                    status=WorkflowStatus.PENDING
                ),
                WorkflowStep(
                    step_id="step_5",
                    step_name="Post-Pit Analysis",
                    description="Verify pit stop time and car status",
                    status=WorkflowStatus.PENDING
                ),
            ]
        )
        
        return workflow
    
    def _create_tire_change_workflow(
        self,
        event: RaceEvent,
        telemetry: TelemetryData,
        ai_recommendation: Optional[str] = None,
        confidence_score: Optional[float] = None
    ) -> Workflow:
        """Create a tire change strategy workflow."""
        workflow = Workflow(
            workflow_id=f"wf_tire_{uuid.uuid4().hex[:8]}",
            workflow_name="Tire Strategy Adjustment",
            action_type=WorkflowAction.TIRE_CHANGE,
            driver_id=telemetry.driver_id,
            team=telemetry.team,
            current_lap=telemetry.current_lap,
            triggered_by_event=event.event_id,
            description=f"Adjust tire strategy for {telemetry.driver_id}",
            priority=2,
            requires_approval=True,
            ai_recommendation=ai_recommendation,
            confidence_score=confidence_score,
            risk_assessment="Medium - tire performance degrading but manageable",
            execution_plan={
                "current_compound": telemetry.tire_compound.value,
                "recommended_compound": "hard",
                "tire_age": telemetry.tire_age,
                "average_wear": telemetry.average_tire_wear,
            },
            steps=[
                WorkflowStep(
                    step_id="step_1",
                    step_name="Analyze Tire Data",
                    description="Review tire wear patterns and temperatures",
                    status=WorkflowStatus.PENDING
                ),
                WorkflowStep(
                    step_id="step_2",
                    step_name="Strategy Decision",
                    description="Determine optimal tire compound and timing",
                    status=WorkflowStatus.PENDING
                ),
                WorkflowStep(
                    step_id="step_3",
                    step_name="Communicate Plan",
                    description="Brief driver and pit crew on strategy",
                    status=WorkflowStatus.PENDING
                ),
            ]
        )
        
        return workflow
    
    def _create_weather_response_workflow(
        self,
        event: RaceEvent,
        telemetry: TelemetryData,
        ai_recommendation: Optional[str] = None,
        confidence_score: Optional[float] = None
    ) -> Workflow:
        """Create a weather response workflow."""
        workflow = Workflow(
            workflow_id=f"wf_weather_{uuid.uuid4().hex[:8]}",
            workflow_name="Weather Response Strategy",
            action_type=WorkflowAction.WEATHER_RESPONSE,
            driver_id=telemetry.driver_id,
            team=telemetry.team,
            current_lap=telemetry.current_lap,
            triggered_by_event=event.event_id,
            description=f"Respond to weather change: {telemetry.weather.value}",
            priority=1,
            requires_approval=True,
            ai_recommendation=ai_recommendation,
            confidence_score=confidence_score,
            risk_assessment="High - weather changes affect grip and strategy",
            execution_plan={
                "current_weather": telemetry.weather.value,
                "rain_probability": telemetry.rain_probability,
                "current_tires": telemetry.tire_compound.value,
                "recommended_tires": "intermediate" if telemetry.rain_probability > 70 else "wet",
            },
            steps=[
                WorkflowStep(
                    step_id="step_1",
                    step_name="Monitor Weather",
                    description="Track weather radar and conditions",
                    status=WorkflowStatus.PENDING
                ),
                WorkflowStep(
                    step_id="step_2",
                    step_name="Tire Selection",
                    description="Choose appropriate tire compound",
                    status=WorkflowStatus.PENDING
                ),
                WorkflowStep(
                    step_id="step_3",
                    step_name="Setup Adjustment",
                    description="Adjust car setup for wet conditions",
                    status=WorkflowStatus.PENDING
                ),
                WorkflowStep(
                    step_id="step_4",
                    step_name="Driver Briefing",
                    description="Brief driver on grip levels and strategy",
                    status=WorkflowStatus.PENDING
                ),
            ]
        )
        
        return workflow
    
    def _create_incident_response_workflow(
        self,
        event: RaceEvent,
        telemetry: TelemetryData,
        ai_recommendation: Optional[str] = None,
        confidence_score: Optional[float] = None
    ) -> Workflow:
        """Create an incident response workflow."""
        workflow = Workflow(
            workflow_id=f"wf_incident_{uuid.uuid4().hex[:8]}",
            workflow_name="Incident Response",
            action_type=WorkflowAction.INCIDENT_RESPONSE,
            driver_id=telemetry.driver_id,
            team=telemetry.team,
            current_lap=telemetry.current_lap,
            triggered_by_event=event.event_id,
            description=f"Respond to incident: {event.title}",
            priority=1,
            requires_approval=False,  # Incidents need immediate response
            ai_recommendation=ai_recommendation,
            confidence_score=confidence_score,
            risk_assessment="Critical - immediate action required",
            execution_plan={
                "incident_type": event.event_type.value,
                "severity": event.severity.value,
            },
            steps=[
                WorkflowStep(
                    step_id="step_1",
                    step_name="Assess Situation",
                    description="Evaluate incident severity and impact",
                    status=WorkflowStatus.PENDING
                ),
                WorkflowStep(
                    step_id="step_2",
                    step_name="Driver Communication",
                    description="Check driver status and car condition",
                    status=WorkflowStatus.PENDING
                ),
                WorkflowStep(
                    step_id="step_3",
                    step_name="Action Decision",
                    description="Determine if pit stop or retirement needed",
                    status=WorkflowStatus.PENDING
                ),
            ]
        )
        
        return workflow
    
    def _assess_pit_stop_risk(self, telemetry: TelemetryData) -> str:
        """Assess risk level for pit stop."""
        if telemetry.position <= 3:
            return "High - Leading position, risk of losing places"
        elif telemetry.position <= 10:
            return "Medium - Points position, manageable risk"
        else:
            return "Low - Outside points, minimal position risk"
    
    async def create_workflow_from_event(
        self,
        event: RaceEvent,
        telemetry: TelemetryData,
        ai_recommendation: Optional[str] = None,
        confidence_score: Optional[float] = None
    ) -> Optional[Workflow]:
        """Create appropriate workflow based on event type."""
        workflow = None
        
        # Determine workflow type based on event
        if event.event_type.value in ["tire_wear_high"]:
            workflow = self._create_pit_stop_workflow(event, telemetry, ai_recommendation, confidence_score)
        elif event.event_type.value in ["weather_change"]:
            workflow = self._create_weather_response_workflow(event, telemetry, ai_recommendation, confidence_score)
        elif event.event_type.value in ["engine_overheating", "speed_anomaly", "crash_risk"]:
            workflow = self._create_incident_response_workflow(event, telemetry, ai_recommendation, confidence_score)
        elif event.event_type.value in ["pit_stop_window"]:
            workflow = self._create_tire_change_workflow(event, telemetry, ai_recommendation, confidence_score)
        
        if workflow:
            workflow.status = WorkflowStatus.PENDING
            if workflow.requires_approval:
                workflow.status = WorkflowStatus.AWAITING_APPROVAL
                workflow.approval_requested_at = datetime.utcnow()
            
            self.workflows.append(workflow)
            await self._notify_callbacks(workflow)
            
        return workflow
    
    async def approve_workflow(self, workflow_id: str, approver_id: str) -> bool:
        """Approve a workflow."""
        workflow = self.get_workflow(workflow_id)
        if not workflow:
            return False
        
        workflow.status = WorkflowStatus.APPROVED
        workflow.approved_by = approver_id
        workflow.approved_at = datetime.utcnow()
        
        # Start workflow execution
        await self._execute_workflow(workflow)
        await self._notify_callbacks(workflow)
        
        return True
    
    async def reject_workflow(self, workflow_id: str, reason: str) -> bool:
        """Reject a workflow."""
        workflow = self.get_workflow(workflow_id)
        if not workflow:
            return False
        
        workflow.status = WorkflowStatus.REJECTED
        workflow.rejection_reason = reason
        await self._notify_callbacks(workflow)
        
        return True
    
    async def _execute_workflow(self, workflow: Workflow):
        """Execute workflow steps."""
        workflow.status = WorkflowStatus.IN_PROGRESS
        workflow.started_at = datetime.utcnow()
        
        # Simulate step execution
        for step in workflow.steps:
            step.status = WorkflowStatus.IN_PROGRESS
            step.started_at = datetime.utcnow()
            
            # Simulate step processing
            await asyncio.sleep(0.5)
            
            step.status = WorkflowStatus.COMPLETED
            step.completed_at = datetime.utcnow()
            step.result = {"status": "success"}
        
        workflow.status = WorkflowStatus.COMPLETED
        workflow.completed_at = datetime.utcnow()
        workflow.execution_result = {"status": "success", "message": "Workflow completed successfully"}
        
        await self._notify_callbacks(workflow)
    
    def get_workflow(self, workflow_id: str) -> Optional[Workflow]:
        """Get workflow by ID."""
        for workflow in self.workflows:
            if workflow.workflow_id == workflow_id:
                return workflow
        return None
    
    def get_pending_workflows(self, driver_id: Optional[str] = None) -> List[Workflow]:
        """Get all pending workflows awaiting approval."""
        pending = [w for w in self.workflows if w.status == WorkflowStatus.AWAITING_APPROVAL]
        if driver_id:
            pending = [w for w in pending if w.driver_id == driver_id]
        return pending
    
    def get_active_workflows(self, driver_id: Optional[str] = None) -> List[Workflow]:
        """Get all active workflows."""
        active = [w for w in self.workflows if w.status in [
            WorkflowStatus.PENDING,
            WorkflowStatus.IN_PROGRESS,
            WorkflowStatus.AWAITING_APPROVAL
        ]]
        if driver_id:
            active = [w for w in active if w.driver_id == driver_id]
        return active
    
    def get_workflow_history(self, driver_id: Optional[str] = None) -> List[Workflow]:
        """Get workflow history."""
        if driver_id:
            return [w for w in self.workflows if w.driver_id == driver_id]
        return self.workflows

# Made with Bob
