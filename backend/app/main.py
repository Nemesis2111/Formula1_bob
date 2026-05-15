"""
FastAPI main application for F1 Race Operations Platform.
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio
from typing import List
import json

from .config import settings
from .services import (
    TelemetrySimulator,
    EventProcessor,
    ICAWorkflowOrchestrator,
    BobIntegrationService,
    AuditLogger
)
from .models.telemetry import TelemetryData
from .models.events import RaceEvent
from .models.workflows import Workflow
from .models.insights import AIInsight


# Global service instances
telemetry_simulator: TelemetrySimulator = None
event_processor: EventProcessor = None
workflow_orchestrator: ICAWorkflowOrchestrator = None
bob_service: BobIntegrationService = None
audit_logger: AuditLogger = None

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                print(f"Error broadcasting to websocket: {e}")

manager = ConnectionManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events."""
    # Startup
    global telemetry_simulator, event_processor, workflow_orchestrator, bob_service, audit_logger
    
    print("🏎️  Initializing F1 Race Operations Platform...")
    
    # Initialize services
    telemetry_simulator = TelemetrySimulator()
    event_processor = EventProcessor()
    workflow_orchestrator = ICAWorkflowOrchestrator()
    bob_service = BobIntegrationService()
    audit_logger = AuditLogger()
    
    # Register callbacks for event-driven architecture
    async def on_event_detected(event: RaceEvent):
        """Handle detected race events."""
        # Log event detection
        audit_logger.log_event_detected(event)
        
        # Broadcast event to connected clients
        await manager.broadcast({
            "type": "event",
            "data": json.loads(event.model_dump_json())
        })
        
        # Generate AI insight for the event
        if event.requires_action:
            # Get current telemetry for the driver
            telemetry = await telemetry_simulator.generate_telemetry(event.driver_id)
            insight = await bob_service.generate_insight_for_event(telemetry, event)
            
            # Log AI insight generation
            audit_logger.log_ai_insight_generated(insight)
            
            # Broadcast insight
            await manager.broadcast({
                "type": "insight",
                "data": json.loads(insight.model_dump_json())
            })
            
            # Create workflow if needed
            workflow = await workflow_orchestrator.create_workflow_from_event(
                event, telemetry, insight.summary, insight.confidence_score
            )
            
            if workflow:
                # Log workflow creation
                audit_logger.log_workflow_created(workflow)
                
                # Broadcast workflow
                await manager.broadcast({
                    "type": "workflow",
                    "data": json.loads(workflow.model_dump_json())
                })
    
    async def on_workflow_update(workflow: Workflow):
        """Handle workflow updates."""
        await manager.broadcast({
            "type": "workflow_update",
            "data": json.loads(workflow.model_dump_json())
        })
    
    # Register callbacks
    event_processor.register_callback(on_event_detected)
    workflow_orchestrator.register_callback(on_workflow_update)
    
    print("✅ Services initialized successfully")
    print(f"🌐 Server running on {settings.host}:{settings.port}")
    print(f"📊 CORS enabled for: {settings.cors_origins}")
    
    yield
    
    # Shutdown
    print("🛑 Shutting down F1 Race Operations Platform...")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-Orchestrated Race Operations Platform for Formula 1",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# REST API ENDPOINTS
# ============================================================================

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "operational",
        "endpoints": {
            "telemetry": "/api/telemetry",
            "events": "/api/events",
            "workflows": "/api/workflows",
            "insights": "/api/insights",
            "audit": "/api/audit",
            "websocket": "/ws"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": telemetry_simulator.current_lap if telemetry_simulator else 0,
        "services": {
            "telemetry_simulator": telemetry_simulator is not None,
            "event_processor": event_processor is not None,
            "workflow_orchestrator": workflow_orchestrator is not None,
            "bob_service": bob_service is not None,
            "audit_logger": audit_logger is not None,
        }
    }

# ============================================================================
# TELEMETRY ENDPOINTS
# ============================================================================

@app.get("/api/telemetry/current/{driver_id}")
async def get_current_telemetry(driver_id: str):
    """Get current telemetry data for a specific driver."""
    try:
        telemetry = await telemetry_simulator.generate_telemetry(driver_id)
        return telemetry
    except ValueError as e:
        return {"error": str(e)}, 404

@app.get("/api/telemetry/drivers")
async def get_drivers():
    """Get list of available drivers."""
    return [driver["driver_id"] for driver in telemetry_simulator.drivers]

@app.post("/api/telemetry/simulate/start")
async def start_simulation():
    """Start the race simulation."""
    async def telemetry_callback(telemetry: TelemetryData):
        # Process telemetry through event processor
        events = await event_processor.process_telemetry(telemetry)
        
        # Broadcast telemetry to connected clients
        await manager.broadcast({
            "type": "telemetry",
            "data": json.loads(telemetry.model_dump_json())
        })
    
    # Start simulation in background
    asyncio.create_task(telemetry_simulator.simulate_race(telemetry_callback))
    
    return {"status": "simulation_started", "race_laps": settings.race_laps}

@app.post("/api/telemetry/simulate/reset")
async def reset_simulation():
    """Reset the race simulation."""
    telemetry_simulator.reset()
    return {"status": "simulation_reset"}

# ============================================================================
# EVENTS ENDPOINTS
# ============================================================================

@app.get("/api/events")
async def get_events(driver_id: str = None):
    """Get active race events."""
    events = event_processor.get_active_events(driver_id)
    return events

@app.post("/api/events/{event_id}/acknowledge")
async def acknowledge_event(event_id: str):
    """Acknowledge a race event."""
    success = event_processor.acknowledge_event(event_id)
    if success:
        # Log acknowledgment
        audit_logger.log_event_acknowledged(
            next(e for e in event_processor.events if e.event_id == event_id),
            "user_001",  # TODO: Get from authentication
            "Race Engineer"
        )
        return {"status": "acknowledged"}
    return {"error": "Event not found"}, 404

@app.post("/api/events/{event_id}/resolve")
async def resolve_event(event_id: str):
    """Resolve a race event."""
    success = event_processor.resolve_event(event_id)
    if success:
        # Log resolution
        audit_logger.log_event_resolved(
            next(e for e in event_processor.events if e.event_id == event_id),
            "user_001",  # TODO: Get from authentication
            "Race Engineer"
        )
        return {"status": "resolved"}
    return {"error": "Event not found"}, 404

# ============================================================================
# WORKFLOWS ENDPOINTS
# ============================================================================

@app.get("/api/workflows")
async def get_workflows(driver_id: str = None, status: str = None):
    """Get workflows."""
    if status == "pending":
        workflows = workflow_orchestrator.get_pending_workflows(driver_id)
    elif status == "active":
        workflows = workflow_orchestrator.get_active_workflows(driver_id)
    else:
        workflows = workflow_orchestrator.get_workflow_history(driver_id)
    return workflows

@app.post("/api/workflows/{workflow_id}/approve")
async def approve_workflow(workflow_id: str):
    """Approve a workflow."""
    success = await workflow_orchestrator.approve_workflow(workflow_id, "user_001")
    if success:
        workflow = workflow_orchestrator.get_workflow(workflow_id)
        audit_logger.log_workflow_approved(workflow, "user_001", "Race Engineer")
        return {"status": "approved"}
    return {"error": "Workflow not found"}, 404

@app.post("/api/workflows/{workflow_id}/reject")
async def reject_workflow(workflow_id: str, reason: str = "No reason provided"):
    """Reject a workflow."""
    success = await workflow_orchestrator.reject_workflow(workflow_id, reason)
    if success:
        workflow = workflow_orchestrator.get_workflow(workflow_id)
        audit_logger.log_workflow_rejected(workflow, "user_001", "Race Engineer", reason)
        return {"status": "rejected"}
    return {"error": "Workflow not found"}, 404

# ============================================================================
# INSIGHTS ENDPOINTS
# ============================================================================

@app.get("/api/insights/{insight_id}")
async def get_insight(insight_id: str):
    """Get AI insight by ID."""
    insight = bob_service.get_insight(insight_id)
    if insight:
        return insight
    return {"error": "Insight not found"}, 404

@app.post("/api/insights/{insight_id}/acknowledge")
async def acknowledge_insight(insight_id: str):
    """Acknowledge an AI insight."""
    success = bob_service.acknowledge_insight(insight_id)
    if success:
        insight = bob_service.get_insight(insight_id)
        audit_logger.log_ai_insight_acknowledged(insight, "user_001", "Race Engineer")
        return {"status": "acknowledged"}
    return {"error": "Insight not found"}, 404

@app.post("/api/insights/{insight_id}/implement")
async def implement_insight(insight_id: str, outcome: str = "Implemented successfully"):
    """Mark insight as implemented."""
    success = bob_service.implement_insight(insight_id, outcome)
    if success:
        insight = bob_service.get_insight(insight_id)
        audit_logger.log_ai_insight_implemented(insight, "user_001", "Race Engineer", outcome)
        return {"status": "implemented"}
    return {"error": "Insight not found"}, 404

# ============================================================================
# AUDIT ENDPOINTS
# ============================================================================

@app.get("/api/audit/logs")
async def get_audit_logs(
    driver_id: str = None,
    action: str = None,
    limit: int = 100
):
    """Get audit logs."""
    logs = audit_logger.get_logs(
        driver_id=driver_id,
        action=action,
        limit=limit
    )
    return logs

@app.get("/api/audit/workflow/{workflow_id}")
async def get_workflow_audit_trail(workflow_id: str):
    """Get audit trail for a specific workflow."""
    logs = audit_logger.get_workflow_audit_trail(workflow_id)
    return logs

@app.get("/api/audit/driver/{driver_id}")
async def get_driver_audit_trail(driver_id: str):
    """Get audit trail for a specific driver."""
    logs = audit_logger.get_driver_audit_trail(driver_id)
    return logs

# ============================================================================
# WEBSOCKET ENDPOINTS
# ============================================================================

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """Main WebSocket endpoint for real-time updates."""
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive and handle incoming messages
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Handle different message types
            if message.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
            elif message.get("type") == "subscribe":
                # Handle subscription to specific data streams
                await websocket.send_json({
                    "type": "subscribed",
                    "streams": ["telemetry", "events", "workflows", "insights"]
                })
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        print(f"WebSocket error: {e}")
        manager.disconnect(websocket)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )

# Made with Bob
