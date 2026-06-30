/**
 * Air Canvas — WebSocket Client
 *
 * Manages the WebSocket connection to the backend with automatic
 * reconnection, heartbeat, and message dispatching.
 */
class WebSocketClient {
  constructor(url) {
    this.url = url;
    this.ws = null;
    this.callbacks = {};

    // Reconnection state
    this.reconnectAttempts = 0;
    this.maxReconnectAttempts = 10;
    this.reconnectDelay = 1000;       // Initial delay (ms)
    this.maxReconnectDelay = 30000;   // Cap delay
    this.shouldReconnect = true;

    // Heartbeat
    this.pingInterval = null;
    this.pingPeriod = 30000;          // 30s

    // Status
    this.connected = false;
    this.onStatusChange = null;       // callback(connected)
  }

  /** Register a listener for a message type */
  on(type, callback) {
    if (!this.callbacks[type]) {
      this.callbacks[type] = [];
    }
    this.callbacks[type].push(callback);
  }

  /** Remove a listener */
  off(type, callback) {
    const list = this.callbacks[type];
    if (!list) return;
    this.callbacks[type] = list.filter(cb => cb !== callback);
  }

  /** Connect to the WebSocket server */
  connect() {
    if (this.ws && (this.ws.readyState === WebSocket.OPEN || this.ws.readyState === WebSocket.CONNECTING)) {
      return;
    }

    try {
      this.ws = new WebSocket(this.url);
    } catch (err) {
      console.error('[WS] Connection error:', err);
      this._scheduleReconnect();
      return;
    }

    this.ws.onopen = () => {
      this.reconnectAttempts = 0;
      this.reconnectDelay = 1000;
      this._startHeartbeat();
      this._setConnected(true);
    };

    this.ws.onclose = (event) => {
      this._stopHeartbeat();
      this._setConnected(false);
      if (this.shouldReconnect && !event.wasClean) {
        this._scheduleReconnect();
      }
    };

    this.ws.onerror = () => {
      // onclose will fire after onerror
    };

    this.ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        this._dispatch(data.type, data);
      } catch (e) {
        console.warn('[WS] Failed to parse message:', e);
      }
    };
  }

  /** Send a JSON message to the server */
  send(data) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(data));
    }
  }

  /** Close the connection */
  disconnect() {
    this.shouldReconnect = false;
    this._stopHeartbeat();
    if (this.ws) {
      this.ws.close(1000, 'Client disconnect');
      this.ws = null;
    }
    this._setConnected(false);
  }

  // ── Internal ──────────────────────────────────────────────────

  _dispatch(type, data) {
    const list = this.callbacks[type];
    if (list) {
      list.forEach(cb => cb(data));
    }
  }

  _setConnected(state) {
    const changed = state !== this.connected;
    this.connected = state;
    if (changed && this.onStatusChange) {
      this.onStatusChange(state);
    }
  }

  _scheduleReconnect() {
    if (!this.shouldReconnect || this.reconnectAttempts >= this.maxReconnectAttempts) {
      console.warn('[WS] Max reconnection attempts reached.');
      return;
    }

    const delay = Math.min(
      this.reconnectDelay * Math.pow(1.5, this.reconnectAttempts),
      this.maxReconnectDelay
    );
    this.reconnectAttempts++;

    setTimeout(() => {
      if (this.shouldReconnect) {
        this.connect();
      }
    }, delay);
  }

  _startHeartbeat() {
    this._stopHeartbeat();
    this.pingInterval = setInterval(() => {
      this.send({ type: 'ping' });
    }, this.pingPeriod);
  }

  _stopHeartbeat() {
    if (this.pingInterval) {
      clearInterval(this.pingInterval);
      this.pingInterval = null;
    }
  }
}
