import { Link } from 'react-router-dom'
import { FileText, MessageSquare, TrendingUp, Bot, Briefcase, ArrowRight, CheckCircle, Circle } from 'lucide-react'
import { useState, useEffect } from 'react'
import { getProgress, getNextAction } from '../utils/progressTracker'
import ShaderBackground from '../components/ui/shader-background'
import './Dashboard.css'

function Dashboard() {
  const [userName, setUserName] = useState('User')
  const [userProgress, setUserProgress] = useState({
    resumeUploaded: false,
    skillsAnalyzed: false,
    mockInterviewsTaken: 0,
    internshipMatches: 0,
    careerReadinessScore: 0,
    lastInterviewScore: null,
    careerStage: 'Getting Started',
    targetRole: 'Data Analyst'
  })
  const [nextAction, setNextAction] = useState(null)

  // Function to load progress data
  const loadProgressData = () => {
    // Get user data from localStorage or API
    const user = JSON.parse(localStorage.getItem('user') || '{}')
    if (user.email) {
      const name = user.email.split('@')[0]
      setUserName(name.charAt(0).toUpperCase() + name.slice(1))
    }

    // Load user progress
    const progress = getProgress()
    setUserProgress(progress)
    
    // Get next recommended action
    const action = getNextAction(progress)
    setNextAction(action)
  }

  useEffect(() => {
    // Load progress on mount
    loadProgressData()

    // Listen for storage changes (when progress is updated from other pages)
    const handleStorageChange = (e) => {
      if (e.key === 'userProgress' || e.key === null) {
        loadProgressData()
      }
    }

    // Listen for custom progress update event
    const handleProgressUpdate = () => {
      loadProgressData()
    }

    window.addEventListener('storage', handleStorageChange)
    window.addEventListener('progressUpdated', handleProgressUpdate)

    // Also reload when window gains focus (user returns to tab)
    const handleFocus = () => {
      loadProgressData()
    }
    window.addEventListener('focus', handleFocus)

    return () => {
      window.removeEventListener('storage', handleStorageChange)
      window.removeEventListener('progressUpdated', handleProgressUpdate)
      window.removeEventListener('focus', handleFocus)
    }
  }, [])

  return (
    <>
      <ShaderBackground />
      <div className="dashboard-container-new">
        {/* Left Column */}
        <div className="dashboard-left">
          {/* AI Mentor Card */}
          <Link to="/ai-mentor" className="ai-mentor-card">
            <div className="ai-mentor-icon">
              <Bot size={32} color="white" strokeWidth={2} />
            </div>
            <div className="ai-mentor-info">
              <h2 className="ai-mentor-title-new">AI Mentor</h2>
              <p className="ai-mentor-greeting">
                Hi {userName}, I can help you prepare for {userProgress.targetRole} roles. 
                What should we work on today?
              </p>
            </div>
            <button className="ask-mentor-btn">
              Ask Mentor <ArrowRight size={16} />
            </button>
          </Link>

          {/* Career Readiness Score */}
          <div className="readiness-card">
            <h3 className="card-title">Career Readiness Score</h3>
            <div className="readiness-circle">
              <svg className="progress-ring" width="180" height="180">
                <circle
                  className="progress-ring-bg"
                  cx="90"
                  cy="90"
                  r="70"
                />
                <circle
                  className="progress-ring-fill"
                  cx="90"
                  cy="90"
                  r="70"
                  style={{
                    strokeDasharray: `${2 * Math.PI * 70}`,
                    strokeDashoffset: `${2 * Math.PI * 70 * (1 - userProgress.careerReadinessScore / 100)}`
                  }}
                />
              </svg>
              <div className="readiness-score">
                <span className="score-number">{userProgress.careerReadinessScore}</span>
                <span className="score-percent">%</span>
                <p className="score-label">Overall Interview Readiness</p>
              </div>
            </div>
          </div>

          {/* Progress Summary */}
          <div className="progress-card">
            <h3 className="card-title">Progress Summary</h3>
            <div className="progress-list">
              <div className="progress-item">
                {userProgress.resumeUploaded ? (
                  <CheckCircle size={20} className="progress-icon completed" />
                ) : (
                  <Circle size={20} className="progress-icon pending" />
                )}
                <span className="progress-text">Resume Uploaded</span>
                {userProgress.resumeUploaded && (
                  <CheckCircle size={20} className="progress-check" />
                )}
              </div>
              <div className="progress-item">
                {userProgress.skillsAnalyzed ? (
                  <CheckCircle size={20} className="progress-icon completed" />
                ) : (
                  <Circle size={20} className="progress-icon pending" />
                )}
                <span className="progress-text">Skills Analyzed</span>
                {userProgress.skillsAnalyzed && (
                  <CheckCircle size={20} className="progress-check" />
                )}
              </div>
              <div className="progress-item">
                <span className="progress-number">{userProgress.mockInterviewsTaken}</span>
                <span className="progress-text">Mock Interview Taken</span>
                <span className="progress-count">{userProgress.mockInterviewsTaken}</span>
              </div>
              <div className="progress-item">
                <span className="progress-number">{userProgress.internshipMatches}</span>
                <span className="progress-text">Internship Matches Found</span>
                <span className="progress-count">{userProgress.internshipMatches}</span>
              </div>
            </div>
          </div>
        </div>

        {/* Right Column */}
        <div className="dashboard-right">
          <h2 className="section-title">Career Readiness Score</h2>
          
          <div className="features-grid">
            {/* Resume Analyzer */}
            <div className="feature-card">
              <div className="feature-icon resume-icon">
                <FileText size={24} color="white" />
              </div>
              <div className="feature-content">
                <h3 className="feature-title">AI Resume Analyzer</h3>
                <div className="feature-status">
                  Status: <span className={userProgress.resumeUploaded ? 'status-completed' : 'status-pending'}>
                    {userProgress.resumeUploaded ? 'Completed' : 'Not Started'}
                  </span>
                </div>
              </div>
              <Link to="/resume" className="feature-btn resume-btn">
                {userProgress.resumeUploaded ? 'View Analysis' : 'Upload Resume'} <ArrowRight size={16} />
              </Link>
            </div>

            {/* Interview Simulator */}
            <div className="feature-card">
              <div className="feature-icon interview-icon">
                <MessageSquare size={24} color="white" />
              </div>
              <div className="feature-content">
                <h3 className="feature-title">AI Interview Simulator</h3>
                <div className="feature-status">
                  Last Score: <span className="status-score">
                    {userProgress.lastInterviewScore ? `${userProgress.lastInterviewScore}%` : 'N/A'}
                  </span>
                </div>
                {userProgress.lastInterviewScore && (
                  <div className="score-bar">
                    <div 
                      className="score-fill" 
                      style={{ width: `${userProgress.lastInterviewScore}%` }}
                    ></div>
                  </div>
                )}
              </div>
              <Link to="/interview" className="feature-btn interview-btn">
                Continue Interview <ArrowRight size={16} />
              </Link>
            </div>

            {/* Career Roadmap */}
            <div className="feature-card">
              <div className="feature-icon career-icon">
                <TrendingUp size={24} color="white" />
              </div>
              <div className="feature-content">
                <h3 className="feature-title">AI Career Roadmap</h3>
                <div className="feature-status">
                  Current Stage: <span className="status-stage">{userProgress.careerStage}</span>
                </div>
                <div className="stage-progress">
                  <CheckCircle size={16} className="stage-check" />
                  <div className="stage-line"></div>
                  <Circle size={16} className="stage-pending" />
                </div>
              </div>
              <Link to="/career" className="feature-btn career-btn">
                View Roadmap <ArrowRight size={16} />
              </Link>
            </div>

            {/* Internship Discovery */}
            <div className="feature-card">
              <div className="feature-icon internship-icon">
                <Briefcase size={24} color="white" />
              </div>
              <div className="feature-content">
                <h3 className="feature-title">Internship Discovery</h3>
                <div className="feature-status">
                  <span className="status-matches">{userProgress.internshipMatches}</span> Verified Matches
                </div>
                <div className="matches-bar">
                  <div 
                    className="matches-fill" 
                    style={{ width: `${Math.min(userProgress.internshipMatches * 10, 100)}%` }}
                  ></div>
                </div>
              </div>
              <Link to="/internship-profile" className="feature-btn internship-btn">
                View Matches <ArrowRight size={16} />
              </Link>
            </div>
          </div>

          {/* Next Best Action */}
          {nextAction && (
            <div className="next-action-card">
              <h3 className="next-action-title">Next Best Action</h3>
              <p className="next-action-text">{nextAction.title}</p>
              <Link to={nextAction.link} className="next-action-btn">
                {nextAction.action} <ArrowRight size={16} />
              </Link>
            </div>
          )}
        </div>
      </div>
    </>
  )
}

export default Dashboard
