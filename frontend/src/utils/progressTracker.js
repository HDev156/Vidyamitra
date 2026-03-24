/**
 * Progress Tracker Utility
 * Manages user progress data in localStorage
 */

const PROGRESS_KEY = 'userProgress'

const defaultProgress = {
  resumeUploaded: false,
  skillsAnalyzed: false,
  mockInterviewsTaken: 0,
  internshipMatches: 0,
  careerReadinessScore: 0,
  lastInterviewScore: null,
  careerStage: 'Getting Started',
  targetRole: 'Data Analyst'
}

/**
 * Get user progress from localStorage
 */
export const getProgress = () => {
  try {
    const saved = localStorage.getItem(PROGRESS_KEY)
    if (saved) {
      return { ...defaultProgress, ...JSON.parse(saved) }
    }
    return defaultProgress
  } catch (error) {
    console.error('Error loading progress:', error)
    return defaultProgress
  }
}

/**
 * Update user progress in localStorage
 */
export const updateProgress = (updates) => {
  try {
    const current = getProgress()
    const updated = { ...current, ...updates }
    
    // Recalculate career readiness score
    updated.careerReadinessScore = calculateReadinessScore(updated)
    
    localStorage.setItem(PROGRESS_KEY, JSON.stringify(updated))
    
    // Dispatch custom event to notify dashboard of progress update
    window.dispatchEvent(new CustomEvent('progressUpdated', { detail: updated }))
    
    return updated
  } catch (error) {
    console.error('Error updating progress:', error)
    return getProgress()
  }
}

/**
 * Calculate career readiness score based on progress
 */
const calculateReadinessScore = (progress) => {
  let score = 0
  
  // Resume uploaded: 20 points
  if (progress.resumeUploaded) score += 20
  
  // Skills analyzed: 20 points
  if (progress.skillsAnalyzed) score += 20
  
  // Mock interviews: 30 points (10 points per interview, max 3)
  score += Math.min(progress.mockInterviewsTaken * 10, 30)
  
  // Last interview score: 20 points (based on performance)
  if (progress.lastInterviewScore) {
    score += Math.round(progress.lastInterviewScore * 0.2)
  }
  
  // Internship matches: 10 points (2 points per match, max 5)
  score += Math.min(progress.internshipMatches * 2, 10)
  
  return Math.min(score, 100)
}

/**
 * Mark resume as uploaded
 */
export const markResumeUploaded = () => {
  return updateProgress({ 
    resumeUploaded: true,
    skillsAnalyzed: true // Assume skills are analyzed when resume is uploaded
  })
}

/**
 * Record mock interview completion
 */
export const recordMockInterview = (score) => {
  const current = getProgress()
  return updateProgress({
    mockInterviewsTaken: current.mockInterviewsTaken + 1,
    lastInterviewScore: score
  })
}

/**
 * Update internship matches count
 */
export const updateInternshipMatches = (count) => {
  return updateProgress({ internshipMatches: count })
}

/**
 * Update career stage
 */
export const updateCareerStage = (stage) => {
  return updateProgress({ careerStage: stage })
}

/**
 * Update target role
 */
export const updateTargetRole = (role) => {
  return updateProgress({ targetRole: role })
}

/**
 * Reset all progress (for testing)
 */
export const resetProgress = () => {
  localStorage.removeItem(PROGRESS_KEY)
  return defaultProgress
}

/**
 * Get next recommended action based on progress
 */
export const getNextAction = (progress) => {
  if (!progress.resumeUploaded) {
    return {
      title: 'Upload your resume to get personalized recommendations',
      action: 'Upload Resume',
      link: '/resume'
    }
  }
  
  if (!progress.skillsAnalyzed) {
    return {
      title: 'Complete skills analysis to improve your profile',
      action: 'Analyze Skills',
      link: '/resume'
    }
  }
  
  if (progress.mockInterviewsTaken === 0) {
    return {
      title: 'Take your first mock interview to assess readiness',
      action: 'Start Mock Interview',
      link: '/interview'
    }
  }
  
  if (progress.lastInterviewScore && progress.lastInterviewScore < 70) {
    return {
      title: 'Improve your interview skills with more practice',
      action: 'Practice Interview',
      link: '/interview'
    }
  }
  
  if (progress.internshipMatches === 0) {
    return {
      title: 'Find internship opportunities matching your skills',
      action: 'Find Internships',
      link: '/internship-profile'
    }
  }
  
  return {
    title: 'Continue building your career roadmap',
    action: 'View Career Path',
    link: '/career'
  }
}
