import React from 'react'

export default function AIMentorTest() {
  console.log('AIMentorTest component loaded!')
  
  return (
    <div style={{
      position: 'fixed',
      inset: 0,
      background: '#050508',
      color: 'white',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      fontSize: '24px',
      zIndex: 9999
    }}>
      <div>
        <h1>AI Mentor Test Page</h1>
        <p style={{ fontSize: '14px', marginTop: '10px', opacity: 0.5 }}>
          If you see this, React is working!
        </p>
      </div>
    </div>
  )
}
