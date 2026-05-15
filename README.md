# AI-Orchestrated Race Operations Platform

## Overview

An intelligent Formula 1 race operations platform that combines real-time telemetry monitoring, AI-powered strategy recommendations, and enterprise workflow orchestration inspired by IBM + Ferrari operational intelligence systems.

## Features

### Frontend (React)
- **Live Telemetry Dashboard**: Real-time race metrics, driver status, tire wear, weather conditions
- **AI Insights Panel**: IBM Bob-powered recommendations with confidence scores
- **Workflow & Approval Queue**: Human-in-the-loop decision management
- **Audit & Governance Panel**: Complete decision history and compliance tracking
- **Real-Time Visualization**: Dynamic charts and telemetry graphs

### Backend (Python FastAPI)
- **Telemetry Simulation Engine**: Realistic F1 race data generation
- **Event Processing Layer**: Intelligent anomaly detection and alerting
- **ICA Workflow Integration**: Multi-agent orchestration and coordination
- **IBM Bob Integration**: AI-assisted strategy analysis and recommendations
- **Governance & Audit Logging**: Enterprise-grade compliance and traceability

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (React)                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  Telemetry   │  │  AI Insights │  │   Workflow   │      │
│  │  Dashboard   │  │    Panel     │  │    Queue     │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                              │
                    WebSocket + REST API
                              │
┌─────────────────────────────────────────────────────────────┐
│                   Backend (FastAPI)                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  Telemetry   │  │    Event     │  │     ICA      │      │
│  │  Simulator   │  │  Processor   │  │   Workflow   │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│  ┌──────────────┐  ┌──────────────┐                        │
│  │  IBM Bob     │  │  Governance  │                        │
│  │ Integration  │  │   & Audit    │                        │
│  └──────────────┘  └──────────────┘                        │
└─────────────────────────────────────────────────────────────┘
```

## Project Structure

```
race-operations-platform/
├── backend/                    # Python FastAPI backend
│   ├── app/
│   │   ├── main.py            # FastAPI application entry
│   │   ├── config.py          # Configuration management
│   │   ├── models/            # Data models
│   │   ├── services/          # Business logic
│   │   │   ├── telemetry_simulator.py
│   │   │   ├── event_processor.py
│   │   │   ├── ica_workflow.py
│   │   │   ├── bob_integration.py
│   │   │   └── audit_logger.py
│   │   ├── api/               # API routes
│   │   └── websocket/         # WebSocket handlers
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                   # React frontend
│   ├── src/
│   │   ├── components/
│   │   │   ├── TelemetryDashboard/
│   │   │   ├── AIInsightsPanel/
│   │   │   ├── WorkflowQueue/
│   │   │   ├── AuditPanel/
│   │   │   └── Visualizations/
│   │   ├── services/          # API clients
│   │   ├── hooks/             # Custom React hooks
│   │   └── App.jsx
│   ├── package.json
│   └── vite.config.js
└── docker-compose.yml
```

## Technology Stack

### Backend
- **FastAPI**: High-performance async Python web framework
- **WebSockets**: Real-time bidirectional communication
- **Pydantic**: Data validation and settings management
- **SQLAlchemy**: Database ORM (for audit logs)
- **Redis**: Caching and pub/sub messaging

### Frontend
- **React 18**: Modern UI library
- **Vite**: Fast build tool
- **TailwindCSS**: Utility-first styling
- **Recharts**: Data visualization
- **Socket.io-client**: WebSocket client
- **React Query**: Server state management

## Getting Started

### Prerequisites
- Python 3.11+
- Node.js 18+
- Docker & Docker Compose (optional)

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

### Docker Setup

```bash
docker-compose up --build
```

## API Endpoints

### REST API
- `GET /api/telemetry/current` - Get current telemetry data
- `GET /api/telemetry/history` - Get historical telemetry
- `GET /api/insights` - Get AI-generated insights
- `GET /api/workflows` - Get pending workflows
- `POST /api/workflows/{id}/approve` - Approve workflow
- `POST /api/workflows/{id}/reject` - Reject workflow
- `GET /api/audit/logs` - Get audit logs

### WebSocket
- `/ws/telemetry` - Real-time telemetry stream
- `/ws/events` - Real-time event notifications
- `/ws/workflows` - Workflow status updates

## Key Features Demonstrated

### 1. Real-Time Telemetry Simulation
Generates realistic F1 race data including:
- Lap times and positions
- Tire degradation (soft, medium, hard compounds)
- Weather conditions (temperature, rain probability)
- Fuel levels and engine health
- Speed and sector times

### 2. Event-Driven Processing
Detects critical events:
- High tire wear (>80%)
- Engine overheating (>105°C)
- Weather changes (rain probability >70%)
- Crash risks (speed anomalies)
- Strategic pit stop windows

### 3. ICA Workflow Orchestration
Automated workflows for:
- Incident response
- Strategy adjustments
- Pit stop coordination
- Risk mitigation
- Team notifications

### 4. IBM Bob AI Integration
AI-powered capabilities:
- Strategy recommendations
- Risk assessment
- Performance predictions
- Decision reasoning
- Natural language summaries

### 5. Human-in-the-Loop Governance
- Approval workflows for critical decisions
- Confidence scoring for AI recommendations
- Escalation paths for high-risk scenarios
- Complete audit trails

### 6. Enterprise Audit & Compliance
- Immutable decision logs
- Timestamp tracking
- User attribution
- Workflow history
- Regulatory compliance

## Use Cases

1. **Tire Strategy Optimization**: AI detects high tire wear and recommends pit stop timing
2. **Weather Response**: System alerts team to incoming rain and suggests tire changes
3. **Incident Management**: Automated workflow triggers for crashes or mechanical failures
4. **Performance Monitoring**: Real-time analysis of lap times and competitor strategies
5. **Risk Mitigation**: Proactive alerts for engine overheating or fuel concerns

## Development Roadmap

- [x] Project structure and architecture
- [ ] Backend telemetry simulation
- [ ] Event processing engine
- [ ] ICA workflow integration
- [ ] IBM Bob AI integration
- [ ] Frontend dashboard components
- [ ] Real-time WebSocket communication
- [ ] Audit logging system
- [ ] Authentication & authorization
- [ ] Deployment configuration
- [ ] Testing suite
- [ ] Documentation

## Contributing

This is a demonstration project showcasing AI-orchestrated operational intelligence for Formula 1 racing.

## License

MIT License

## Acknowledgments

Inspired by IBM + Ferrari's real-time operational intelligence systems and modern AI-driven race strategy platforms.