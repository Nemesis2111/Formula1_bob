import { useState, useEffect } from 'react'
import api from './services/api'
import './App.css'

function App() {
  const [connected, setConnected] = useState(false)
  const [simulationRunning, setSimulationRunning] = useState(false)
  const [telemetryData, setTelemetryData] = useState({})
  const [events, setEvents] = useState([])
  const [workflows, setWorkflows] = useState([])
  const [insights, setInsights] = useState([])
  const [auditLogs, setAuditLogs] = useState([])
  const [selectedDriver, setSelectedDriver] = useState('HAM')
  const [drivers, setDrivers] = useState([])

  useEffect(() => {
    // Initialize connection
    initializeApp()

    // Cleanup on unmount
    return () => {
      api.disconnectWebSocket()
    }
  }, [])

  const initializeApp = async () => {
    try {
      // Check backend health
      const health = await api.healthCheck()
      console.log('Backend health:', health)

      // Get available drivers
      const driversList = await api.getDrivers()
      setDrivers(driversList)

      // Connect WebSocket
      api.connectWebSocket(handleWebSocketMessage)
      setConnected(true)

      // Load initial data
      await loadInitialData()
    } catch (error) {
      console.error('Failed to initialize app:', error)
    }
  }

  const handleWebSocketMessage = (message) => {
    console.log('WebSocket message:', message.type)

    switch (message.type) {
      case 'telemetry':
        setTelemetryData(prev => ({
          ...prev,
          [message.data.driver_id]: message.data
        }))
        break

      case 'event':
        setEvents(prev => [message.data, ...prev].slice(0, 50))
        break

      case 'workflow':
      case 'workflow_update':
        setWorkflows(prev => {
          const existing = prev.findIndex(w => w.workflow_id === message.data.workflow_id)
          if (existing >= 0) {
            const updated = [...prev]
            updated[existing] = message.data
            return updated
          }
          return [message.data, ...prev].slice(0, 50)
        })
        break

      case 'insight':
        setInsights(prev => [message.data, ...prev].slice(0, 50))
        break

      default:
        console.log('Unknown message type:', message.type)
    }
  }

  const loadInitialData = async () => {
    try {
      const [eventsData, workflowsData, logsData] = await Promise.all([
        api.getEvents(),
        api.getWorkflows(null, 'pending'),
        api.getAuditLogs(null, null, 20)
      ])

      setEvents(eventsData)
      setWorkflows(workflowsData)
      setAuditLogs(logsData)
    } catch (error) {
      console.error('Failed to load initial data:', error)
    }
  }

  const handleStartSimulation = async () => {
    try {
      await api.startSimulation()
      setSimulationRunning(true)
    } catch (error) {
      console.error('Failed to start simulation:', error)
    }
  }

  const handleResetSimulation = async () => {
    try {
      await api.resetSimulation()
      setSimulationRunning(false)
      setTelemetryData({})
      setEvents([])
      setWorkflows([])
      setInsights([])
    } catch (error) {
      console.error('Failed to reset simulation:', error)
    }
  }

  const handleApproveWorkflow = async (workflowId) => {
    try {
      await api.approveWorkflow(workflowId)
      // Refresh workflows
      const updated = await api.getWorkflows(null, 'pending')
      setWorkflows(updated)
    } catch (error) {
      console.error('Failed to approve workflow:', error)
    }
  }

  const handleRejectWorkflow = async (workflowId) => {
    try {
      await api.rejectWorkflow(workflowId, 'Rejected by user')
      // Refresh workflows
      const updated = await api.getWorkflows(null, 'pending')
      setWorkflows(updated)
    } catch (error) {
      console.error('Failed to reject workflow:', error)
    }
  }

  const currentTelemetry = telemetryData[selectedDriver]
  const driverEvents = events.filter(e => e.driver_id === selectedDriver)
  const driverWorkflows = workflows.filter(w => w.driver_id === selectedDriver)

  return (
    <div className="min-h-screen bg-f1-dark text-white">
      {/* Header */}
      <header className="bg-f1-gray border-b border-gray-700 p-4">
        <div className="container mx-auto flex justify-between items-center">
          <div>
            <h1 className="text-2xl font-bold text-f1-red">🏎️ F1 Race Operations Platform</h1>
            <p className="text-sm text-gray-400">AI-Orchestrated Race Intelligence</p>
          </div>
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2">
              <div className={`w-3 h-3 rounded-full ${connected ? 'bg-green-500' : 'bg-red-500'}`}></div>
              <span className="text-sm">{connected ? 'Connected' : 'Disconnected'}</span>
            </div>
            <select
              value={selectedDriver}
              onChange={(e) => setSelectedDriver(e.target.value)}
              className="bg-f1-gray border border-gray-600 rounded px-3 py-2"
            >
              {drivers.map(driver => (
                <option key={driver} value={driver}>{driver}</option>
              ))}
            </select>
            {!simulationRunning ? (
              <button onClick={handleStartSimulation} className="btn-primary">
                Start Simulation
              </button>
            ) : (
              <button onClick={handleResetSimulation} className="btn-secondary">
                Reset
              </button>
            )}
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto p-4">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          
          {/* Telemetry Dashboard */}
          <div className="card">
            <h2 className="text-xl font-bold mb-4 text-f1-red">📊 Live Telemetry - {selectedDriver}</h2>
            {currentTelemetry ? (
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <p className="text-gray-400 text-sm">Lap</p>
                  <p className="text-2xl font-bold">{currentTelemetry.current_lap}</p>
                </div>
                <div>
                  <p className="text-gray-400 text-sm">Position</p>
                  <p className="text-2xl font-bold">P{currentTelemetry.position}</p>
                </div>
                <div>
                  <p className="text-gray-400 text-sm">Speed</p>
                  <p className="text-xl">{currentTelemetry.speed.toFixed(1)} km/h</p>
                </div>
                <div>
                  <p className="text-gray-400 text-sm">Tire Wear</p>
                  <p className="text-xl">{((currentTelemetry.tire_wear_fl + currentTelemetry.tire_wear_fr + currentTelemetry.tire_wear_rl + currentTelemetry.tire_wear_rr) / 4).toFixed(1)}%</p>
                </div>
                <div>
                  <p className="text-gray-400 text-sm">Engine Temp</p>
                  <p className="text-xl">{currentTelemetry.engine_temp.toFixed(1)}°C</p>
                </div>
                <div>
                  <p className="text-gray-400 text-sm">Fuel</p>
                  <p className="text-xl">{currentTelemetry.fuel_remaining.toFixed(1)} kg</p>
                </div>
                <div className="col-span-2">
                  <p className="text-gray-400 text-sm">Tire Compound</p>
                  <p className="text-lg capitalize">{currentTelemetry.tire_compound} ({currentTelemetry.tire_age} laps)</p>
                </div>
                <div className="col-span-2">
                  <p className="text-gray-400 text-sm">Weather</p>
                  <p className="text-lg capitalize">{currentTelemetry.weather.replace('_', ' ')}</p>
                </div>
              </div>
            ) : (
              <p className="text-gray-400">No telemetry data available. Start simulation to begin.</p>
            )}
          </div>

          {/* Events Panel */}
          <div className="card">
            <h2 className="text-xl font-bold mb-4 text-f1-red">⚠️ Active Events</h2>
            <div className="space-y-2 max-h-96 overflow-y-auto">
              {driverEvents.length > 0 ? (
                driverEvents.map(event => (
                  <div key={event.event_id} className="bg-f1-dark p-3 rounded border-l-4 border-yellow-500">
                    <div className="flex justify-between items-start">
                      <div>
                        <p className="font-semibold">{event.title}</p>
                        <p className="text-sm text-gray-400">{event.description}</p>
                        <span className={`badge badge-${event.severity === 'critical' ? 'danger' : event.severity === 'high' ? 'warning' : 'info'} mt-2`}>
                          {event.severity}
                        </span>
                      </div>
                    </div>
                  </div>
                ))
              ) : (
                <p className="text-gray-400">No active events</p>
              )}
            </div>
          </div>

          {/* AI Insights Panel */}
          <div className="card">
            <h2 className="text-xl font-bold mb-4 text-f1-red">🤖 AI Insights</h2>
            <div className="space-y-2 max-h-96 overflow-y-auto">
              {insights.length > 0 ? (
                insights.slice(0, 5).map(insight => (
                  <div key={insight.insight_id} className="bg-f1-dark p-3 rounded border-l-4 border-blue-500">
                    <p className="font-semibold">{insight.title}</p>
                    <p className="text-sm text-gray-400 mt-1">{insight.summary}</p>
                    <div className="flex gap-2 mt-2">
                      <span className="badge badge-info">
                        Confidence: {(insight.confidence_score * 100).toFixed(0)}%
                      </span>
                      <span className={`badge badge-${insight.risk_level === 'high' ? 'danger' : insight.risk_level === 'medium' ? 'warning' : 'success'}`}>
                        {insight.risk_level} risk
                      </span>
                    </div>
                  </div>
                ))
              ) : (
                <p className="text-gray-400">No AI insights yet</p>
              )}
            </div>
          </div>

          {/* Workflow & Approval Queue */}
          <div className="card">
            <h2 className="text-xl font-bold mb-4 text-f1-red">✅ Workflow Approvals</h2>
            <div className="space-y-3 max-h-96 overflow-y-auto">
              {driverWorkflows.length > 0 ? (
                driverWorkflows.map(workflow => (
                  <div key={workflow.workflow_id} className="bg-f1-dark p-3 rounded border-l-4 border-green-500">
                    <p className="font-semibold">{workflow.workflow_name}</p>
                    <p className="text-sm text-gray-400 mt-1">{workflow.description}</p>
                    <div className="flex gap-2 mt-2">
                      <span className="badge badge-info">Priority: {workflow.priority}</span>
                      <span className="badge badge-warning">{workflow.status}</span>
                    </div>
                    {workflow.status === 'awaiting_approval' && (
                      <div className="flex gap-2 mt-3">
                        <button
                          onClick={() => handleApproveWorkflow(workflow.workflow_id)}
                          className="btn-primary text-sm"
                        >
                          Approve
                        </button>
                        <button
                          onClick={() => handleRejectWorkflow(workflow.workflow_id)}
                          className="btn-secondary text-sm"
                        >
                          Reject
                        </button>
                      </div>
                    )}
                  </div>
                ))
              ) : (
                <p className="text-gray-400">No pending workflows</p>
              )}
            </div>
          </div>

        </div>

        {/* Audit & Governance Panel */}
        <div className="card mt-4">
          <h2 className="text-xl font-bold mb-4 text-f1-red">📋 Audit Trail</h2>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="border-b border-gray-700">
                <tr>
                  <th className="text-left p-2">Timestamp</th>
                  <th className="text-left p-2">Action</th>
                  <th className="text-left p-2">Actor</th>
                  <th className="text-left p-2">Driver</th>
                  <th className="text-left p-2">Status</th>
                </tr>
              </thead>
              <tbody>
                {auditLogs.slice(0, 10).map(log => (
                  <tr key={log.log_id} className="border-b border-gray-800">
                    <td className="p-2">{new Date(log.timestamp).toLocaleTimeString()}</td>
                    <td className="p-2">{log.action_description}</td>
                    <td className="p-2">{log.actor_name || log.actor_id}</td>
                    <td className="p-2">{log.driver_id || '-'}</td>
                    <td className="p-2">
                      <span className={`badge ${log.success ? 'badge-success' : 'badge-danger'}`}>
                        {log.success ? 'Success' : 'Failed'}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </main>
    </div>
  )
}

export default App

// Made with Bob
