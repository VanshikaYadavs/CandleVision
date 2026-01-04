import React from 'react';

function SimpleApp() {
  return (
    <div style={{ padding: '20px', backgroundColor: '#0a0e27', color: 'white', minHeight: '100vh' }}>
      <h1 style={{ color: '#00ff88' }}>🕯️ CandleVision</h1>
      <p>Simple test page - if you see this, React is working!</p>
      <div style={{ marginTop: '20px' }}>
        <button style={{ padding: '10px 20px', backgroundColor: '#00ff88', color: 'black', border: 'none', borderRadius: '5px' }}>
          Test Button
        </button>
      </div>
    </div>
  );
}

export default SimpleApp;