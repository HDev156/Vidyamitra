import React from 'react'

function MinimalApp() {
  return (
    <div style={{ 
      padding: '40px', 
      fontFamily: 'Arial, sans-serif',
      backgroundColor: '#f0f0f0',
      minHeight: '100vh'
    }}>
      <h1 style={{ color: '#333', marginBottom: '20px' }}>
        🎉 VidyaMitra Frontend is Working!
      </h1>
      <div style={{ 
        backgroundColor: 'white', 
        padding: '20px', 
        borderRadius: '8px',
        boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
      }}>
        <h2>System Status:</h2>
        <ul>
          <li>✅ React is loaded</li>
          <li>✅ Vite dev server is running</li>
          <li>✅ JavaScript is executing</li>
          <li>✅ Styles are working</li>
        </ul>
        <p><strong>Time:</strong> {new Date().toLocaleString()}</p>
        <p><strong>URL:</strong> {window.location.href}</p>
      </div>
    </div>
  )
}

export default MinimalApp