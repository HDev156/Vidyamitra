/**
 * Demo Data Setter for VidyaMitra Dashboard
 * 
 * Run this in the browser console to populate the dashboard with sample data:
 * 
 * To set demo data:
 *   setDemoData()
 * 
 * To reset data:
 *   resetDemoData()
 * 
 * To customize data:
 *   setCustomData({ resumeUploaded: true, mockInterviewsTaken: 2 })
 */

function setDemoData() {
  const demoProgress = {
    resumeUploaded: true,
    skillsAnalyzed: true,
    mockInterviewsTaken: 1,
    internshipMatches: 6,
    careerReadinessScore: 68,
    lastInterviewScore: 74,
    careerStage: 'Upskilling',
    targetRole: 'Data Analyst'
  }
  
  localStorage.setItem('userProgress', JSON.stringify(demoProgress))
  console.log('✅ Demo data set successfully!')
  console.log('📊 Progress:', demoProgress)
  console.log('🔄 Refresh the page to see changes')
  
  return demoProgress
}

function resetDemoData() {
  localStorage.removeItem('userProgress')
  localStorage.removeItem('demoDataSet')
  console.log('✅ Demo data reset successfully!')
  console.log('🔄 Refresh the page to see changes')
}

function setCustomData(customProgress) {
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
  
  const progress = { ...defaultProgress, ...customProgress }
  
  // Recalculate career readiness score
  let score = 0
  if (progress.resumeUploaded) score += 20
  if (progress.skillsAnalyzed) score += 20
  score += Math.min(progress.mockInterviewsTaken * 10, 30)
  if (progress.lastInterviewScore) {
    score += Math.round(progress.lastInterviewScore * 0.2)
  }
  score += Math.min(progress.internshipMatches * 2, 10)
  progress.careerReadinessScore = Math.min(score, 100)
  
  localStorage.setItem('userProgress', JSON.stringify(progress))
  console.log('✅ Custom data set successfully!')
  console.log('📊 Progress:', progress)
  console.log('🔄 Refresh the page to see changes')
  
  return progress
}

// Example presets
const presets = {
  beginner: {
    resumeUploaded: false,
    skillsAnalyzed: false,
    mockInterviewsTaken: 0,
    internshipMatches: 0,
    lastInterviewScore: null,
    careerStage: 'Getting Started',
    targetRole: 'Software Engineer'
  },
  
  intermediate: {
    resumeUploaded: true,
    skillsAnalyzed: true,
    mockInterviewsTaken: 2,
    internshipMatches: 3,
    lastInterviewScore: 65,
    careerStage: 'Learning',
    targetRole: 'Full Stack Developer'
  },
  
  advanced: {
    resumeUploaded: true,
    skillsAnalyzed: true,
    mockInterviewsTaken: 5,
    internshipMatches: 10,
    lastInterviewScore: 88,
    careerStage: 'Job Ready',
    targetRole: 'Senior Developer'
  }
}

function setPreset(presetName) {
  if (!presets[presetName]) {
    console.error('❌ Invalid preset. Available presets:', Object.keys(presets))
    return
  }
  
  return setCustomData(presets[presetName])
}

// Make functions available globally
window.setDemoData = setDemoData
window.resetDemoData = resetDemoData
window.setCustomData = setCustomData
window.setPreset = setPreset
window.demoPresets = presets

console.log('📊 VidyaMitra Demo Data Helper Loaded!')
console.log('Available commands:')
console.log('  setDemoData() - Set sample data')
console.log('  resetDemoData() - Clear all data')
console.log('  setCustomData({...}) - Set custom data')
console.log('  setPreset("beginner"|"intermediate"|"advanced") - Use preset')
console.log('  demoPresets - View available presets')
