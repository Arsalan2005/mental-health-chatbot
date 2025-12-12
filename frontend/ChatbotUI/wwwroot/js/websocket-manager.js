// WebSocket Manager for Real-time Mental Health Chat
class WebSocketManager {
    constructor() {
        this.socket = null;
        this.dotNetRef = null;
        this.reconnectAttempts = 0;
        this.maxReconnectAttempts = 5;
        this.reconnectDelay = 1000; // Start with 1 second
        this.isConnecting = false;
        this.heartbeatInterval = null;
    }

    async connect(url, dotNetReference) {
        if (this.isConnecting) return;
        
        this.dotNetRef = dotNetReference;
        this.isConnecting = true;

        try {
            console.log(`Connecting to WebSocket: ${url}`);
            this.socket = new WebSocket(url);

            this.socket.onopen = () => {
                console.log('WebSocket connected successfully');
                this.isConnecting = false;
                this.reconnectAttempts = 0;
                this.reconnectDelay = 1000;
                
                // Start heartbeat to keep connection alive
                this.startHeartbeat();
                
                if (this.dotNetRef) {
                    this.dotNetRef.invokeMethodAsync('OnWebSocketConnected');
                }
            };

            this.socket.onmessage = (event) => {
                try {
                    const messageData = JSON.parse(event.data);
                    console.log('WebSocket message received:', messageData);
                    
                    if (this.dotNetRef) {
                        this.dotNetRef.invokeMethodAsync('OnWebSocketMessage', event.data);
                    }
                } catch (error) {
                    console.error('Error parsing WebSocket message:', error);
                }
            };

            this.socket.onclose = (event) => {
                console.log('WebSocket closed:', event.code, event.reason);
                this.isConnecting = false;
                this.stopHeartbeat();
                
                if (this.dotNetRef) {
                    this.dotNetRef.invokeMethodAsync('OnWebSocketDisconnected');
                }

                // Attempt reconnection for unexpected closures
                if (event.code !== 1000 && this.reconnectAttempts < this.maxReconnectAttempts) {
                    this.scheduleReconnect(url);
                }
            };

            this.socket.onerror = (error) => {
                console.error('WebSocket error:', error);
                this.isConnecting = false;
                
                if (this.reconnectAttempts < this.maxReconnectAttempts) {
                    this.scheduleReconnect(url);
                }
            };

        } catch (error) {
            console.error('Failed to create WebSocket connection:', error);
            this.isConnecting = false;
            
            if (this.dotNetRef) {
                this.dotNetRef.invokeMethodAsync('OnWebSocketDisconnected');
            }
        }
    }

    scheduleReconnect(url) {
        this.reconnectAttempts++;
        const delay = Math.min(this.reconnectDelay * Math.pow(2, this.reconnectAttempts - 1), 30000); // Max 30 seconds
        
        console.log(`Scheduling reconnect attempt ${this.reconnectAttempts}/${this.maxReconnectAttempts} in ${delay}ms`);
        
        setTimeout(() => {
            if (this.reconnectAttempts < this.maxReconnectAttempts) {
                this.connect(url, this.dotNetRef);
            }
        }, delay);
    }

    startHeartbeat() {
        this.heartbeatInterval = setInterval(() => {
            if (this.socket && this.socket.readyState === WebSocket.OPEN) {
                this.sendMessage(JSON.stringify({
                    type: 'heartbeat',
                    timestamp: new Date().toISOString()
                }));
            }
        }, 30000); // Send heartbeat every 30 seconds
    }

    stopHeartbeat() {
        if (this.heartbeatInterval) {
            clearInterval(this.heartbeatInterval);
            this.heartbeatInterval = null;
        }
    }

    sendMessage(message) {
        if (this.socket && this.socket.readyState === WebSocket.OPEN) {
            try {
                this.socket.send(message);
                console.log('Message sent via WebSocket:', message);
                return true;
            } catch (error) {
                console.error('Error sending WebSocket message:', error);
                return false;
            }
        } else {
            console.warn('Cannot send message: WebSocket not connected');
            return false;
        }
    }

    disconnect() {
        this.stopHeartbeat();
        
        if (this.socket) {
            this.socket.close(1000, 'Client disconnecting');
            this.socket = null;
        }
        
        this.reconnectAttempts = this.maxReconnectAttempts; // Prevent reconnection
        this.isConnecting = false;
    }

    getConnectionState() {
        if (!this.socket) return 'DISCONNECTED';
        
        switch (this.socket.readyState) {
            case WebSocket.CONNECTING:
                return 'CONNECTING';
            case WebSocket.OPEN:
                return 'CONNECTED';
            case WebSocket.CLOSING:
                return 'CLOSING';
            case WebSocket.CLOSED:
                return 'CLOSED';
            default:
                return 'UNKNOWN';
        }
    }
}

// Global WebSocket manager instance
let wsManager = new WebSocketManager();

// Export functions for Blazor interop
window.webSocketFunctions = {
    connect: async (url, dotNetReference) => {
        await wsManager.connect(url, dotNetReference);
    },

    sendMessage: (message) => {
        return wsManager.sendMessage(message);
    },

    disconnect: () => {
        wsManager.disconnect();
    },

    getConnectionState: () => {
        return wsManager.getConnectionState();
    }
};

// For ES6 module imports
export async function connect(url, dotNetReference) {
    await wsManager.connect(url, dotNetReference);
}

export function sendMessage(message) {
    return wsManager.sendMessage(message);
}

export function disconnect() {
    wsManager.disconnect();
}

export function getConnectionState() {
    return wsManager.getConnectionState();
}

// Performance monitoring
export function measureLatency() {
    const start = performance.now();
    
    return {
        start,
        end: () => performance.now() - start
    };
}

// Connection health check
export function performHealthCheck() {
    return {
        state: wsManager.getConnectionState(),
        timestamp: new Date().toISOString(),
        reconnectAttempts: wsManager.reconnectAttempts,
        maxReconnectAttempts: wsManager.maxReconnectAttempts
    };
}