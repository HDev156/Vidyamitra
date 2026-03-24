import React, { lazy, Suspense, useState, useEffect } from 'react'

// Lazy import with error handling
const SplineLazy = lazy(() => 
  import('@splinetool/react-spline').catch(err => {
    console.warn('Spline failed to load:', err)
    // Return a fallback component
    return {
      default: () => (
        <div style={{ 
          width: '100%', 
          height: '100%', 
          display: 'flex', 
          alignItems: 'center', 
          justifyContent: 'center',
          flexDirection: 'column',
          gap: '16px'
        }}>
          <div style={{ fontSize: '120px', opacity: 0.6, animation: 'float 4s ease-in-out infinite' }}>
            🤖
          </div>
          <style>{`
            @keyframes float {
              0%, 100% { transform: translateY(0); }
              50% { transform: translateY(-20px); }
            }
          `}</style>
        </div>
      )
    }
  })
)

interface SplineSceneProps {
  scene: string
  className?: string
}

export const SplineScene: React.FC<SplineSceneProps> = ({ scene, className }) => {
  const [hasError, setHasError] = useState(false)

  useEffect(() => {
    // Reset error state when scene changes
    setHasError(false)
  }, [scene])

  if (hasError) {
    return (
      <div style={{ 
        width: '100%', 
        height: '100%', 
        display: 'flex', 
        alignItems: 'center', 
        justifyContent: 'center',
        flexDirection: 'column',
        gap: '16px'
      }}>
        <div style={{ fontSize: '120px', opacity: 0.6, animation: 'float 4s ease-in-out infinite' }}>
          🤖
        </div>
        <style>{`
          @keyframes float {
            0%, 100% { transform: translateY(0); }
            50% { transform: translateY(-20px); }
          }
        `}</style>
      </div>
    )
  }

  return (
    <Suspense
      fallback={
        <div style={{ width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <div style={{ width: 48, height: 48, border: '3px solid rgba(139,92,246,0.3)', borderTopColor: '#8b5cf6', borderRadius: '50%', animation: 'spin 1s linear infinite' }} />
          <style>{`
            @keyframes spin {
              0% { transform: rotate(0deg); }
              100% { transform: rotate(360deg); }
            }
          `}</style>
        </div>
      }
    >
      <SplineLazy scene={scene} className={className} onError={() => setHasError(true)} />
    </Suspense>
  )
}
