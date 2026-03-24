import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'
import './index.css'

console.log('main.jsx loaded!')

const root = document.getElementById('root')
console.log('Root element:', root)

if (!root) {
  document.body.innerHTML = '<div style="color: red; padding: 20px;">ERROR: Root element not found!</div>'
} else {
  try {
    ReactDOM.createRoot(root).render(
      <React.StrictMode>
        <App />
      </React.StrictMode>
    )
    console.log('React app mounted successfully')
  } catch (err) {
    console.error('Failed to mount React:', err)
    document.body.innerHTML = '<div style="color: red; padding: 20px;">ERROR: ' + err.message + '</div>'
  }
}
