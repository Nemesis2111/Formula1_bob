/**
 * API service for communicating with the F1 Race Operations backend
 */

const API_BASE_URL = 'http://localhost:8000';
const WS_URL = 'ws://localhost:8000/ws';

class ApiService {
  constructor() {
    this.ws = null;
    this.wsCallbacks = new Set();
  }

  // ============================================================================
  // WebSocket Methods
  // ============================================================================

  connectWebSocket(onMessage) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      console.log('WebSocket already connected');
      return;
    }

    this.ws = new WebSocket(WS_URL);

    this.ws.onopen = () => {
      console.log('✅ WebSocket connected');
      // Subscribe to all streams
      this.ws.send(JSON.stringify({ type: 'subscribe' }));
    };

    this.ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        // Notify all registered callbacks
        this.wsCallbacks.forEach(callback => callback(data));
        if (onMessage) onMessage(data);
      } catch (error) {
        console.error('Error parsing WebSocket message:', error);
      }
    };

    this.ws.onerror = (error) => {
      console.error('WebSocket error:', error);
    };

    this.ws.onclose = () => {
      console.log('WebSocket disconnected');
      // Attempt to reconnect after 3 seconds
      setTimeout(() => {
        console.log('Attempting to reconnect WebSocket...');
        this.connectWebSocket(onMessage);
      }, 3000);
    };
  }

  registerWebSocketCallback(callback) {
    this.wsCallbacks.add(callback);
  }

  unregisterWebSocketCallback(callback) {
    this.wsCallbacks.delete(callback);
  }

  disconnectWebSocket() {
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
  }

  // ============================================================================
  // HTTP Methods
  // ============================================================================

  async get(endpoint) {
    try {
      const response = await fetch(`${API_BASE_URL}${endpoint}`);
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      return await response.json();
    } catch (error) {
      console.error(`GET ${endpoint} failed:`, error);
      throw error;
    }
  }

  async post(endpoint, data = {}) {
    try {
      const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(data),
      });
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      return await response.json();
    } catch (error) {
      console.error(`POST ${endpoint} failed:`, error);
      throw error;
    }
  }

  // ============================================================================
  // Telemetry Endpoints
  // ============================================================================

  async getCurrentTelemetry(driverId) {
    return this.get(`/api/telemetry/current/${driverId}`);
  }

  async getDrivers() {
    return this.get('/api/telemetry/drivers');
  }

  async startSimulation() {
    return this.post('/api/telemetry/simulate/start');
  }

  async resetSimulation() {
    return this.post('/api/telemetry/simulate/reset');
  }

  // ============================================================================
  // Events Endpoints
  // ============================================================================

  async getEvents(driverId = null) {
    const query = driverId ? `?driver_id=${driverId}` : '';
    return this.get(`/api/events${query}`);
  }

  async acknowledgeEvent(eventId) {
    return this.post(`/api/events/${eventId}/acknowledge`);
  }

  async resolveEvent(eventId) {
    return this.post(`/api/events/${eventId}/resolve`);
  }

  // ============================================================================
  // Workflows Endpoints
  // ============================================================================

  async getWorkflows(driverId = null, status = null) {
    const params = new URLSearchParams();
    if (driverId) params.append('driver_id', driverId);
    if (status) params.append('status', status);
    const query = params.toString() ? `?${params.toString()}` : '';
    return this.get(`/api/workflows${query}`);
  }

  async approveWorkflow(workflowId) {
    return this.post(`/api/workflows/${workflowId}/approve`);
  }

  async rejectWorkflow(workflowId, reason = 'No reason provided') {
    return this.post(`/api/workflows/${workflowId}/reject`, { reason });
  }

  // ============================================================================
  // Insights Endpoints
  // ============================================================================

  async getInsight(insightId) {
    return this.get(`/api/insights/${insightId}`);
  }

  async acknowledgeInsight(insightId) {
    return this.post(`/api/insights/${insightId}/acknowledge`);
  }

  async implementInsight(insightId, outcome = 'Implemented successfully') {
    return this.post(`/api/insights/${insightId}/implement`, { outcome });
  }

  // ============================================================================
  // Audit Endpoints
  // ============================================================================

  async getAuditLogs(driverId = null, action = null, limit = 100) {
    const params = new URLSearchParams();
    if (driverId) params.append('driver_id', driverId);
    if (action) params.append('action', action);
    params.append('limit', limit);
    return this.get(`/api/audit/logs?${params.toString()}`);
  }

  async getWorkflowAuditTrail(workflowId) {
    return this.get(`/api/audit/workflow/${workflowId}`);
  }

  async getDriverAuditTrail(driverId) {
    return this.get(`/api/audit/driver/${driverId}`);
  }

  // ============================================================================
  // Health Check
  // ============================================================================

  async healthCheck() {
    return this.get('/health');
  }
}

// Export singleton instance
export default new ApiService();

// Made with Bob
