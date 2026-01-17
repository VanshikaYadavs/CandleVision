import { createSlice } from '@reduxjs/toolkit';

const initialState = {
  marketData: [],
  notifications: [],
};

const websocketSlice = createSlice({
  name: 'websocket',
  initialState,
  reducers: {
    updateMarketData(state, action) {
      state.marketData = action.payload;
    },
    addNotification(state, action) {
      state.notifications.push(action.payload);
    },
  },
});

export const { updateMarketData, addNotification } = websocketSlice.actions;
export default websocketSlice.reducer;