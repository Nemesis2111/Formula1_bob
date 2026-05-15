# Setup Guide - F1 Race Operations Platform

## Prerequisites

- **Python 3.11+** - Backend runtime
- **Node.js 18+** - Frontend build tools
- **Git** - Version control
- **VS Code** (recommended) - Development environment

## Quick Start

### 1. Clone and Navigate

```bash
cd c:/Users/KaliJohari/Desktop/project
```

### 2. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file from example
copy .env.example .env

# Run the backend server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The backend API will be available at: `http://localhost:8000`

API Documentation: `http://localhost:8000/docs`

### 3. Frontend Setup

Open a new terminal:

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will be available at: `http://localhost:5173`

## Backend API Endpoints

### REST API

#### Telemetry
- `GET /api/telemetry/current/{driver_id}` - Get current telemetry
- `GET /api/telemetry/drivers` - List all drivers
- `POST /api/telemetry/simulate/start` - Start race simulation
- `POST /api/telemetry/simulate/reset` - Reset simulation

#### Events
- `GET /api/events?driver_id={id}` - Get active events
- `POST /api/events/{event_id}/acknowledge` - Acknowledge event
- `POST /api/events/{event_id}/resolve` - Resolve event

#### Workflows
- `GET /api/workflows?status={status}&driver_id={id}` - Get workflows
- `POST /api/workflows/{workflow_id}/approve` - Approve workflow
- `POST /api/workflows/{workflow_id}/reject` - Reject workflow

#### AI Insights
- `GET /api/insights/{insight_id}` - Get insight details
- `POST /api/insights/{insight_id}/acknowledge` - Acknowledge insight
- `POST /api/insights/{insight_id}/implement` - Mark as implemented

#### Audit Logs
- `GET /api/audit/logs?driver_id={id}&limit={n}` - Get audit logs
- `GET /api/audit/workflow/{workflow_id}` - Workflow audit trail
- `GET /api/audit/driver/{driver_id}` - Driver audit trail

### WebSocket

- `ws://localhost:8000/ws` - Real-time updates

WebSocket message types:
- `telemetry` - Real-time telemetry data
- `event` - Race event notifications
- `workflow` - Workflow updates
- `workflow_update` - Workflow status changes
- `insight` - AI-generated insights

## Testing the Platform

### 1. Start Backend

```bash
cd backend
venv\Scripts\activate  # Windows
uvicorn app.main:app --reload
```

### 2. Test API Endpoints

Using curl or Postman:

```bash
# Health check
curl http://localhost:8000/health

# Get drivers list
curl http://localhost:8000/api/telemetry/drivers

# Start simulation
curl -X POST http://localhost:8000/api/telemetry/simulate/start

# Get current telemetry for driver
curl http://localhost:8000/api/telemetry/current/HAM

# Get active events
curl http://localhost:8000/api/events

# Get pending workflows
curl http://localhost:8000/api/workflows?status=pending

# Get audit logs
curl http://localhost:8000/api/audit/logs?limit=10
```

### 3. Test WebSocket Connection

Using JavaScript in browser console:

```javascript
const ws = new WebSocket('ws://localhost:8000/ws');

ws.onopen = () => {
    console.log('Connected to WebSocket');
    ws.send(JSON.stringify({ type: 'subscribe' }));
};

ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    console.log('Received:', data.type, data.data);
};
```

## Development Workflow

### Running the Full Stack

1. **Terminal 1 - Backend:**
   ```bash
   cd backend
   venv\Scripts\activate
   uvicorn app.main:app --reload
   ```

2. **Terminal 2 - Frontend:**
   ```bash
   cd frontend
   npm run dev
   ```

3. **Access the application:**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Simulating a Race

1. Start the backend server
2. Call the start simulation endpoint:
   ```bash
   curl -X POST http://localhost:8000/api/telemetry/simulate/start
   ```
3. Connect to WebSocket to receive real-time updates
4. Monitor events, workflows, and AI insights as they are generated

## Configuration

### Backend Configuration (.env)

```env
# Application
APP_NAME=F1 Race Operations Platform
DEBUG=True
ENVIRONMENT=development

# Server
HOST=0.0.0.0
PORT=8000

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# Simulation
TELEMETRY_UPDATE_INTERVAL=1.0
RACE_LAPS=50
SIMULATION_SPEED=1.0

# IBM Bob Integration
BOB_API_ENABLED=True

# ICA Workflow
ICA_ENABLED=True
WORKFLOW_APPROVAL_TIMEOUT=300
```

### Frontend Configuration

The frontend automatically connects to `http://localhost:8000` for API and WebSocket connections.

## Troubleshooting

### Backend Issues

**Import errors:**
```bash
# Ensure virtual environment is activated
venv\Scripts\activate

# Reinstall dependencies
pip install -r requirements.txt
```

**Port already in use:**
```bash
# Use a different port
uvicorn app.main:app --reload --port 8001
```

**CORS errors:**
- Check that frontend URL is in `CORS_ORIGINS` in `.env`
- Restart backend after changing `.env`

### Frontend Issues

**Module not found:**
```bash
# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

**Connection refused:**
- Ensure backend is running on port 8000
- Check WebSocket URL in frontend code

## Project Structure

```
race-operations-platform/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── config.py            # Configuration
│   │   ├── models/              # Data models
│   │   │   ├── telemetry.py
│   │   │   ├── events.py
│   │   │   ├── workflows.py
│   │   │   ├── insights.py
│   │   │   └── audit.py
│   │   └── services/            # Business logic
│   │       ├── telemetry_simulator.py
│   │       ├── event_processor.py
│   │       ├── ica_workflow.py
│   │       ├── bob_integration.py
│   │       └── audit_logger.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── services/
│   │   └── App.jsx
│   ├── package.json
│   └── vite.config.js
├── README.md
└── SETUP.md
```

## Key Features Demonstrated

### 1. Real-Time Telemetry Simulation
- Generates realistic F1 race data
- Simulates tire degradation, fuel consumption, engine health
- Weather changes and race incidents

### 2. Event-Driven Processing
- Detects critical events (tire wear, engine overheating, etc.)
- Automatic event classification and severity assessment
- Suggested actions for each event

### 3. ICA Workflow Orchestration
- Automated workflow creation from events
- Multi-step workflow execution
- Human-in-the-loop approvals

### 4. IBM Bob AI Integration
- AI-powered strategy recommendations
- Confidence scoring and risk assessment
- Alternative strategy analysis

### 5. Enterprise Governance
- Complete audit trail for all actions
- Immutable logging
- Compliance tracking

## Next Steps

1. **Implement Frontend** - Build React components for the dashboard
2. **Add Authentication** - Implement user authentication and authorization
3. **Database Integration** - Add persistent storage for audit logs
4. **Enhanced AI** - Integrate with actual IBM Bob API
5. **Real-time Analytics** - Add performance metrics and dashboards
6. **Testing** - Add unit tests and integration tests
7. **Deployment** - Containerize with Docker and deploy to cloud

## Support

For issues or questions:
- Check the API documentation at `/docs`
- Review the code comments in source files
- Examine the example requests in this guide

## License

MIT License - See LICENSE file for details