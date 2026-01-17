import { updateMarketData, addNotification } from '../store/websocketSlice';
import store from '../store';

let socket: WebSocket | null = null;

export const connectWebSocket = () => {
  socket = new WebSocket(`${import.meta.env.VITE_WS_URL || 'ws://localhost:8000'}/market-data`);

  socket.onopen = () => {
    console.log('WebSocket connection established');
  };

  socket.onmessage = (event) => {
    const data = JSON.parse(event.data);

    if (data.type === 'marketData') {
      store.dispatch(updateMarketData(data.payload));
    } else if (data.type === 'notification') {
      store.dispatch(addNotification(data.payload));
    }
  };

  socket.onclose = () => {
    console.log('WebSocket connection closed');
    setTimeout(connectWebSocket, 5000); // Reconnect after 5 seconds
  };

  socket.onerror = (error) => {
    console.error('WebSocket error:', error);
  };
};

export const disconnectWebSocket = () => {
  if (socket) {
    socket.close();
    socket = null;
  }
};