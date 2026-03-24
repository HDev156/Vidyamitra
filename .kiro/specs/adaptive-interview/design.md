# Adaptive Mock Interview System - Design Document

## 1. System Architecture

### 1.1 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (React)                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Profile    │  │  Interview   │  │   Report     │      │
│  │   Setup      │  │   Session    │  │   Viewer     │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                            │
                    ┌───────▼────────┐
                    │   API Gateway   │
                    │   (FastAPI)     │
                    └───────┬────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
┌───────▼────────┐  ┌──────▼──────┐  ┌────────▼────────┐
│  Interview     │  │  Question   │  │   Evaluation    │
│  Service       │  │  Engine     │  │   Service       │
└───────┬────────┘  └──────┬──────┘  └────────┬────────┘
        │                   │                   │
        └───────────────────┼───────────────────┘
                            │
                    ┌───────▼────────┐
                    │   AI Service    │
                    │  (Gemini API)   │
                    └───────┬────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
┌───────▼────────┐  ┌──────▼──────┐  ┌────────▼────────┐
│   MongoDB      │  │    Redis    │  │   File Storage  │
│  (Persistent)  │  │  (Sessions) │  │   (Reports)     │
└────────────────┘  └─────────────┘  └─────────────────┘
```

### 1.2 Component Responsibilities

**Frontend Components:**
- Profile Setup: Collect user skills, experience, preferences
- Interview Session: Real-time interview interface with timer
- Report Viewer: Display comprehensive performance analysis

**Backend Services:**
- Interview Service: Session management, state tracking
- Question Engine: Adaptive question generation and selection
- Evaluation Service: Answer analysis and scoring
- AI Service: Gemini integration for NLP tasks

**Data Stores:**
- MongoDB: Persistent storage (profiles, sessions, reports)
- Redis: Session state, caching, real-time data
- File Storage: Generated reports, code submissions

## 2. Data Models

### 2.1 Interview Profile

```python
class InterviewProfile(BaseModel):
    id: str
    user_id: str
    desired_role: str
    skills: List[SkillLevel]  # [{skill: "Python", level: "Intermediate"}]
    years_of_experience: int
    interview_focus: List[str]  # ["Conceptual", "Coding", "Problem-solving"]
    created_at: datetime
    updated_at: datetime

class SkillLevel(BaseModel):
    skill: str
    level: str  # "Beginner", "Intermediate", "Advanced"
    priority: int  # 1-5, how important this skill is
```

### 2.2 Interview Session

```python
class InterviewSession(BaseModel):
    id: str
    user_id: str
    profile_id: str
    interview_type: str  # "technical", "soft_skills", "mixed"
    status: str  # "active", "paused", "completed", "expired"
    current_question_index: int
    questions: List[Question]
    answers: List[Answer]
    difficulty_curve: Dict[str, List[str]]  # {skill: [difficulty_levels]}
    cheating_indicators: CheatingIndicators
    started_at: datetime
    paused_at: Optional[datetime]
    completed_at: Optional[datetime]
    expires_at: datetime

class Question(BaseModel):
    id: str
    skill: str
    difficulty: str  # "Easy", "Medium", "Hard", "Expert"
    type: str  # "conceptual", "coding", "behavioral", "situational"
    question_text: str
    expected_topics: List[str]
    time_limit: int  # seconds
    reasoning_depth: int  # 1-5
    metadata: Dict[str, Any]

class Answer(BaseModel):
    question_id: str
    answer_text: str
    code_solution: Optional[str]
    approach_explanation: Optional[str]
    time_taken: int
    submitted_at: datetime
    evaluation: Optional[Evaluation]
```


### 2.3 Evaluation & Report

```python
class Evaluation(BaseModel):
    correctness: float  # 0-100
    explanation_quality: float  # 0-100
    reasoning_depth: float  # 0-100
    technical_accuracy: Optional[float]  # 0-100 (for technical)
    clarity: Optional[float]  # 0-100 (for soft skills)
    confidence: Optional[float]  # 0-100 (for soft skills)
    structure: Optional[float]  # 0-100 (for soft skills)
    feedback: str
    next_difficulty: str
    follow_up_question: Optional[str]

class CheatingIndicators(BaseModel):
    tab_switches: int = 0
    long_inactivity_count: int = 0
    paste_attempts: int = 0
    suspiciously_fast_answers: int = 0
    severity: str = "none"  # "none", "low", "medium", "high"

class PerformanceReport(BaseModel):
    session_id: str
    user_id: str
    declared_skills: Dict[str, str]  # {skill: level}
    actual_skill_levels: Dict[str, str]  # {skill: detected_level}
    skill_wise_performance: Dict[str, SkillPerformance]
    difficulty_progression: Dict[str, List[str]]
    soft_skills_feedback: Optional[SoftSkillsFeedback]
    overall_score: float  # 0-100
    interview_readiness: str
    next_steps: List[str]
    cheating_flags: List[CheatingFlag]
    time_management: TimeManagement
    generated_at: datetime

class SkillPerformance(BaseModel):
    strengths: List[str]
    weaknesses: List[str]
    recommended_level: str
    score: float

class SoftSkillsFeedback(BaseModel):
    clarity: float
    confidence: float
    structure: float
    star_usage: str  # "excellent", "good", "needs_improvement"

class CheatingFlag(BaseModel):
    type: str
    severity: str
    timestamp: datetime
    description: str
```

## 3. API Endpoints


### 3.1 Profile Management

```
POST /api/adaptive-interview/profile
- Create or update interview profile
- Request: InterviewProfile
- Response: {profile_id, message}

GET /api/adaptive-interview/profile/{user_id}
- Get user's interview profile
- Response: InterviewProfile

PUT /api/adaptive-interview/profile/{profile_id}
- Update existing profile
- Request: Partial<InterviewProfile>
- Response: InterviewProfile
```

### 3.2 Interview Session

```
POST /api/adaptive-interview/session/start
- Start new interview session
- Request: {profile_id, interview_type, config}
- Response: {session_id, first_question, instructions}

GET /api/adaptive-interview/session/{session_id}
- Get session status and progress
- Response: {status, current_question, progress, time_remaining}

POST /api/adaptive-interview/session/{session_id}/pause
- Pause active session
- Response: {message, resume_token}

POST /api/adaptive-interview/session/{session_id}/resume
- Resume paused session
- Request: {resume_token}
- Response: {current_question, time_remaining}

POST /api/adaptive-interview/session/{session_id}/end
- End session early
- Response: {report_id, message}
```

### 3.3 Question & Answer Flow

```
GET /api/adaptive-interview/session/{session_id}/question/next
- Get next question (adaptive)
- Response: Question

POST /api/adaptive-interview/session/{session_id}/answer
- Submit answer for evaluation
- Request: {question_id, answer_text, code_solution?, time_taken, metadata}
- Response: {evaluation, next_question?, interview_complete?}

POST /api/adaptive-interview/session/{session_id}/followup
- Get follow-up question
- Request: {question_id, answer_id}
- Response: {followup_question}
```

### 3.4 Reporting

```
GET /api/adaptive-interview/report/{session_id}
- Get comprehensive performance report
- Response: PerformanceReport

GET /api/adaptive-interview/reports/user/{user_id}
- Get all reports for user
- Query: {limit, offset, sort}
- Response: {reports: [PerformanceReport], total, page}

GET /api/adaptive-interview/report/{report_id}/pdf
- Download report as PDF
- Response: PDF file
```

### 3.5 Analytics & Monitoring

```
POST /api/adaptive-interview/session/{session_id}/track
- Track user activity (tab switches, etc.)
- Request: {event_type, timestamp, metadata}
- Response: {acknowledged}

GET /api/adaptive-interview/analytics/user/{user_id}
- Get user's interview analytics
- Response: {total_interviews, avg_score, skill_trends}
```

## 4. Adaptive Question Engine


### 4.1 Question Selection Algorithm

```python
def select_next_question(session: InterviewSession, 
                        last_evaluation: Optional[Evaluation]) -> Question:
    """
    Adaptive question selection based on performance
    """
    # Get current skill being tested
    current_skill = get_current_skill(session)
    
    # Determine difficulty level
    if last_evaluation is None:
        # First question - use declared level
        difficulty = map_level_to_difficulty(
            session.profile.get_skill_level(current_skill)
        )
    else:
        # Adjust based on performance
        difficulty = adjust_difficulty(
            current_difficulty=session.current_difficulty,
            evaluation=last_evaluation,
            difficulty_curve=session.difficulty_curve[current_skill]
        )
    
    # Get question from pool
    question = question_pool.get_question(
        skill=current_skill,
        difficulty=difficulty,
        interview_type=session.interview_type,
        exclude_ids=session.asked_question_ids
    )
    
    return question

def adjust_difficulty(current_difficulty: str, 
                     evaluation: Evaluation,
                     difficulty_curve: List[str]) -> str:
    """
    Adjust difficulty based on performance
    """
    # Calculate performance score
    performance = (
        evaluation.correctness * 0.4 +
        evaluation.explanation_quality * 0.3 +
        evaluation.reasoning_depth * 0.3
    )
    
    # Difficulty adjustment rules
    if performance >= 85 and evaluation.correctness >= 90:
        # Excellent - increase difficulty
        new_difficulty = increase_difficulty(current_difficulty)
    elif performance < 50 or evaluation.correctness < 40:
        # Poor - decrease difficulty
        new_difficulty = decrease_difficulty(current_difficulty)
    else:
        # Maintain current difficulty
        new_difficulty = current_difficulty
    
    # Apply confidence curve (max 2 shifts per skill)
    shifts = count_difficulty_shifts(difficulty_curve)
    if shifts >= 2:
        new_difficulty = current_difficulty
    
    return new_difficulty
```

### 4.2 Difficulty Mapping

```python
DIFFICULTY_LEVELS = {
    "Beginner": "Easy",
    "Intermediate": "Medium",
    "Advanced": "Hard"
}

DIFFICULTY_PROGRESSION = {
    "Easy": ["Easy", "Medium"],
    "Medium": ["Easy", "Medium", "Hard"],
    "Hard": ["Medium", "Hard", "Expert"],
    "Expert": ["Hard", "Expert"]
}
```

## 5. AI Integration Strategy


### 5.1 Gemini Prompts

**Question Generation Prompt:**
```
You are an expert technical interviewer for {role} positions.

Generate a {difficulty} level {question_type} question for {skill}.

Requirements:
- Difficulty: {difficulty}
- Skill focus: {skill}
- Interview type: {interview_type}
- Expected reasoning depth: {reasoning_depth}/5
- Time limit: {time_limit} seconds

The question should:
1. Be specific and unambiguous
2. Test practical understanding
3. Allow for explanation and reasoning
4. Be appropriate for {experience_level} candidates

Return JSON:
{
  "question_text": "...",
  "expected_topics": ["topic1", "topic2"],
  "hints": ["hint1", "hint2"],
  "evaluation_criteria": ["criteria1", "criteria2"]
}
```

**Answer Evaluation Prompt:**
```
You are evaluating a candidate's answer in a {interview_type} interview.

Question: {question_text}
Expected Topics: {expected_topics}
Candidate's Answer: {answer_text}
Code Solution: {code_solution}

Evaluate on:
1. Correctness (0-100): Is the answer factually correct?
2. Explanation Quality (0-100): How well did they explain?
3. Reasoning Depth (0-100): Did they show deep understanding?
4. Technical Accuracy (0-100): For technical questions only
5. Clarity (0-100): For soft skills only
6. Confidence (0-100): For soft skills only
7. Structure (0-100): For soft skills only

Provide:
- Scores for each criterion
- Specific feedback (2-3 sentences)
- What they did well
- What needs improvement
- Recommended next difficulty level

Act as a professional interviewer - be constructive, not harsh.

Return JSON with all scores and feedback.
```

**Follow-up Question Prompt:**
```
You are conducting an interview. Based on the candidate's answer, 
generate a natural follow-up question.

Original Question: {question}
Candidate's Answer: {answer}
Performance: {performance_level}

Generate a follow-up that:
1. Probes deeper into their answer
2. Tests edge cases or assumptions
3. Feels natural and conversational
4. Matches their demonstrated skill level

Return only the follow-up question text.
```

### 5.2 Caching Strategy

```python
# Cache frequently used questions
CACHE_CONFIG = {
    "question_pool": {
        "ttl": 3600,  # 1 hour
        "max_size": 1000
    },
    "evaluations": {
        "ttl": 1800,  # 30 minutes
        "max_size": 500
    },
    "session_state": {
        "ttl": 86400,  # 24 hours
        "max_size": 10000
    }
}
```

## 6. Professional Interviewer Behavior


### 6.1 Response Templates

```python
INTERVIEWER_RESPONSES = {
    "acknowledgement": [
        "I see.",
        "Interesting approach.",
        "Go on.",
        "Tell me more about that.",
        "That's a good point."
    ],
    "encouragement": [
        "You're on the right track.",
        "Good thinking.",
        "That's a solid start.",
        "I like your approach."
    ],
    "probing": [
        "Can you elaborate on that?",
        "What made you choose that approach?",
        "How would you handle edge cases?",
        "What are the trade-offs here?"
    ],
    "transition": [
        "Let's move to the next question.",
        "Alright, let's explore another area.",
        "Now, I'd like to ask you about...",
        "Let's shift gears a bit."
    ]
}

def get_interviewer_response(context: str, 
                            performance: float) -> str:
    """
    Select appropriate interviewer response
    """
    if context == "after_answer":
        if performance >= 80:
            return random.choice(INTERVIEWER_RESPONSES["acknowledgement"])
        elif performance >= 50:
            return random.choice(INTERVIEWER_RESPONSES["probing"])
        else:
            return random.choice(INTERVIEWER_RESPONSES["encouragement"])
    
    return random.choice(INTERVIEWER_RESPONSES[context])
```

### 6.2 Timing & Pacing

```python
TIMING_CONFIG = {
    "thinking_pause": (1, 2),  # seconds before follow-up
    "acknowledgement_delay": (0.5, 1),  # seconds before acknowledgement
    "question_transition": 2,  # seconds between questions
    "evaluation_display": 3  # seconds to show evaluation
}
```

## 7. Anti-Cheating System


### 7.1 Detection Rules

```python
class CheatingDetector:
    """Detect potential cheating behaviors"""
    
    THRESHOLDS = {
        "tab_switches": {
            "low": 3,
            "medium": 6,
            "high": 10
        },
        "inactivity_duration": 120,  # seconds
        "paste_attempts": {
            "low": 1,
            "medium": 3,
            "high": 5
        },
        "answer_speed": {
            "suspiciously_fast": 0.3  # 30% of expected time
        }
    }
    
    def detect_tab_switch(self, session_id: str):
        """Track tab switching"""
        session = get_session(session_id)
        session.cheating_indicators.tab_switches += 1
        
        if session.cheating_indicators.tab_switches >= self.THRESHOLDS["tab_switches"]["high"]:
            self.flag_cheating(session_id, "tab_switches", "high")
    
    def detect_inactivity(self, session_id: str, duration: int):
        """Track long inactivity"""
        if duration > self.THRESHOLDS["inactivity_duration"]:
            session = get_session(session_id)
            session.cheating_indicators.long_inactivity_count += 1
            self.flag_cheating(session_id, "inactivity", "medium")
    
    def detect_paste(self, session_id: str):
        """Track paste attempts"""
        session = get_session(session_id)
        session.cheating_indicators.paste_attempts += 1
        
        if session.cheating_indicators.paste_attempts >= self.THRESHOLDS["paste_attempts"]["medium"]:
            self.flag_cheating(session_id, "paste_attempts", "medium")
    
    def detect_fast_answer(self, session_id: str, 
                          time_taken: int, 
                          expected_time: int):
        """Detect suspiciously fast answers"""
        if time_taken < expected_time * self.THRESHOLDS["answer_speed"]["suspiciously_fast"]:
            self.flag_cheating(session_id, "fast_answer", "low")
    
    def calculate_severity(self, indicators: CheatingIndicators) -> str:
        """Calculate overall cheating severity"""
        score = 0
        
        if indicators.tab_switches >= self.THRESHOLDS["tab_switches"]["high"]:
            score += 3
        elif indicators.tab_switches >= self.THRESHOLDS["tab_switches"]["medium"]:
            score += 2
        elif indicators.tab_switches >= self.THRESHOLDS["tab_switches"]["low"]:
            score += 1
        
        if indicators.paste_attempts >= self.THRESHOLDS["paste_attempts"]["high"]:
            score += 3
        elif indicators.paste_attempts >= self.THRESHOLDS["paste_attempts"]["medium"]:
            score += 2
        
        if indicators.long_inactivity_count >= 3:
            score += 2
        
        if indicators.suspiciously_fast_answers >= 3:
            score += 2
        
        if score >= 6:
            return "high"
        elif score >= 3:
            return "medium"
        elif score >= 1:
            return "low"
        else:
            return "none"
```

## 8. Report Generation


### 8.1 Report Generation Algorithm

```python
async def generate_performance_report(session: InterviewSession) -> PerformanceReport:
    """
    Generate comprehensive performance report
    """
    # 1. Analyze skill-wise performance
    skill_performance = {}
    for skill in session.profile.skills:
        answers = get_answers_for_skill(session, skill.skill)
        performance = analyze_skill_performance(answers, skill)
        skill_performance[skill.skill] = performance
    
    # 2. Detect actual skill levels
    actual_levels = {}
    for skill, perf in skill_performance.items():
        actual_levels[skill] = detect_skill_level(
            perf.score,
            session.difficulty_curve[skill]
        )
    
    # 3. Generate soft skills feedback (if applicable)
    soft_skills_feedback = None
    if session.interview_type in ["soft_skills", "mixed"]:
        soft_skills_feedback = analyze_soft_skills(session)
    
    # 4. Calculate overall score
    overall_score = calculate_weighted_score(
        skill_performance,
        soft_skills_feedback,
        session.interview_type
    )
    
    # 5. Determine readiness level
    readiness = determine_readiness(
        overall_score,
        skill_performance,
        session.profile.desired_role
    )
    
    # 6. Generate next steps
    next_steps = generate_next_steps(
        skill_performance,
        actual_levels,
        session.profile.declared_skills
    )
    
    # 7. Compile cheating flags
    cheating_flags = compile_cheating_flags(session)
    
    # 8. Analyze time management
    time_management = analyze_time_management(session)
    
    return PerformanceReport(
        session_id=session.id,
        user_id=session.user_id,
        declared_skills=session.profile.get_declared_skills(),
        actual_skill_levels=actual_levels,
        skill_wise_performance=skill_performance,
        difficulty_progression=session.difficulty_curve,
        soft_skills_feedback=soft_skills_feedback,
        overall_score=overall_score,
        interview_readiness=readiness,
        next_steps=next_steps,
        cheating_flags=cheating_flags,
        time_management=time_management,
        generated_at=datetime.utcnow()
    )

def detect_skill_level(score: float, 
                      difficulty_curve: List[str]) -> str:
    """
    Detect actual skill level based on performance
    """
    # Check final difficulty reached
    final_difficulty = difficulty_curve[-1] if difficulty_curve else "Easy"
    
    # Combine score and difficulty
    if score >= 85 and final_difficulty in ["Hard", "Expert"]:
        return "Advanced+"
    elif score >= 75 and final_difficulty == "Hard":
        return "Advanced"
    elif score >= 70 and final_difficulty == "Medium":
        return "Intermediate+"
    elif score >= 60 and final_difficulty == "Medium":
        return "Intermediate"
    elif score >= 50:
        return "Beginner+"
    else:
        return "Beginner"
```

### 8.2 Readiness Assessment

```python
READINESS_CRITERIA = {
    "Ready": {
        "min_overall_score": 80,
        "min_skill_scores": 75,
        "max_weak_skills": 1
    },
    "Almost Ready": {
        "min_overall_score": 70,
        "min_skill_scores": 65,
        "max_weak_skills": 2
    },
    "Needs Practice": {
        "min_overall_score": 55,
        "min_skill_scores": 50,
        "max_weak_skills": 3
    },
    "Needs Significant Improvement": {
        "min_overall_score": 0,
        "min_skill_scores": 0,
        "max_weak_skills": 999
    }
}
```

## 9. Database Schema


### 9.1 MongoDB Collections

**interview_profiles**
```javascript
{
  _id: ObjectId,
  user_id: String (indexed),
  desired_role: String,
  skills: [{
    skill: String,
    level: String,
    priority: Number
  }],
  years_of_experience: Number,
  interview_focus: [String],
  created_at: Date,
  updated_at: Date
}
```

**interview_sessions**
```javascript
{
  _id: ObjectId,
  user_id: String (indexed),
  profile_id: String,
  interview_type: String,
  status: String (indexed),
  current_question_index: Number,
  questions: [Question],
  answers: [Answer],
  difficulty_curve: Object,
  cheating_indicators: Object,
  started_at: Date,
  paused_at: Date,
  completed_at: Date,
  expires_at: Date (indexed, TTL)
}
```

**performance_reports**
```javascript
{
  _id: ObjectId,
  session_id: String (indexed),
  user_id: String (indexed),
  declared_skills: Object,
  actual_skill_levels: Object,
  skill_wise_performance: Object,
  difficulty_progression: Object,
  soft_skills_feedback: Object,
  overall_score: Number,
  interview_readiness: String,
  next_steps: [String],
  cheating_flags: [Object],
  time_management: Object,
  generated_at: Date
}
```

**question_bank**
```javascript
{
  _id: ObjectId,
  skill: String (indexed),
  difficulty: String (indexed),
  type: String (indexed),
  question_text: String,
  expected_topics: [String],
  time_limit: Number,
  reasoning_depth: Number,
  metadata: Object,
  usage_count: Number,
  avg_score: Number,
  created_at: Date
}
```

### 9.2 Indexes

```javascript
// interview_profiles
db.interview_profiles.createIndex({ user_id: 1 }, { unique: true })
db.interview_profiles.createIndex({ "skills.skill": 1 })

// interview_sessions
db.interview_sessions.createIndex({ user_id: 1, status: 1 })
db.interview_sessions.createIndex({ expires_at: 1 }, { expireAfterSeconds: 0 })
db.interview_sessions.createIndex({ session_id: 1 }, { unique: true })

// performance_reports
db.performance_reports.createIndex({ user_id: 1, generated_at: -1 })
db.performance_reports.createIndex({ session_id: 1 }, { unique: true })

// question_bank
db.question_bank.createIndex({ skill: 1, difficulty: 1, type: 1 })
db.question_bank.createIndex({ usage_count: 1 })
```

## 10. Frontend Architecture


### 10.1 Component Structure

```
src/pages/AdaptiveInterview/
├── ProfileSetup/
│   ├── ProfileSetup.jsx
│   ├── SkillSelector.jsx
│   ├── LevelSelector.jsx
│   └── FocusSelector.jsx
├── InterviewSession/
│   ├── InterviewSession.jsx
│   ├── QuestionDisplay.jsx
│   ├── AnswerInput.jsx
│   ├── CodeEditor.jsx
│   ├── Timer.jsx
│   └── ProgressBar.jsx
├── Report/
│   ├── PerformanceReport.jsx
│   ├── SkillBreakdown.jsx
│   ├── DifficultyChart.jsx
│   └── NextSteps.jsx
└── shared/
    ├── InterviewerAvatar.jsx
    ├── CheatingMonitor.jsx
    └── SessionControls.jsx
```

### 10.2 State Management

```javascript
// Redux Store Structure
{
  interview: {
    profile: InterviewProfile | null,
    session: InterviewSession | null,
    currentQuestion: Question | null,
    answers: Answer[],
    timer: {
      remaining: number,
      paused: boolean
    },
    ui: {
      loading: boolean,
      error: string | null,
      showHints: boolean
    }
  },
  cheating: {
    tabSwitches: number,
    lastActivity: timestamp,
    pasteAttempts: number
  },
  report: {
    data: PerformanceReport | null,
    loading: boolean
  }
}
```

### 10.3 Real-time Monitoring

```javascript
// Tab visibility tracking
document.addEventListener('visibilitychange', () => {
  if (document.hidden) {
    trackEvent('tab_switch', { timestamp: Date.now() })
  }
})

// Paste detection
document.addEventListener('paste', (e) => {
  if (isInCodeEditor(e.target)) {
    trackEvent('paste_attempt', { timestamp: Date.now() })
  }
})

// Inactivity tracking
let lastActivity = Date.now()
setInterval(() => {
  const inactivityDuration = Date.now() - lastActivity
  if (inactivityDuration > 120000) { // 2 minutes
    trackEvent('long_inactivity', { duration: inactivityDuration })
  }
}, 30000) // Check every 30 seconds
```

## 11. Security Considerations


### 11.1 Authentication & Authorization

```python
# JWT token with session binding
def create_interview_token(user_id: str, session_id: str) -> str:
    """Create session-specific JWT token"""
    payload = {
        "user_id": user_id,
        "session_id": session_id,
        "exp": datetime.utcnow() + timedelta(hours=24),
        "type": "interview_session"
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")

# Verify session ownership
async def verify_session_access(user_id: str, session_id: str) -> bool:
    """Verify user owns the session"""
    session = await get_session(session_id)
    return session and session.user_id == user_id
```

### 11.2 Input Validation

```python
# Sanitize user inputs
def sanitize_answer(answer: str) -> str:
    """Remove potentially harmful content"""
    # Remove script tags
    answer = re.sub(r'<script[^>]*>.*?</script>', '', answer, flags=re.DOTALL)
    # Limit length
    answer = answer[:10000]  # Max 10k characters
    return answer.strip()

# Validate code submissions
def validate_code(code: str, language: str) -> bool:
    """Validate code submission"""
    # Check for dangerous operations
    dangerous_patterns = [
        r'import\s+os',
        r'import\s+subprocess',
        r'eval\(',
        r'exec\(',
        r'__import__'
    ]
    
    for pattern in dangerous_patterns:
        if re.search(pattern, code):
            raise ValueError(f"Dangerous operation detected: {pattern}")
    
    return True
```

### 11.3 Rate Limiting

```python
RATE_LIMITS = {
    "profile_creation": "5 per hour",
    "session_start": "10 per hour",
    "answer_submission": "100 per hour",
    "report_generation": "20 per hour"
}
```

## 12. Performance Optimization

### 12.1 Caching Strategy

```python
# Redis caching configuration
CACHE_LAYERS = {
    "question_pool": {
        "key_pattern": "questions:{skill}:{difficulty}:{type}",
        "ttl": 3600,  # 1 hour
        "max_entries": 1000
    },
    "session_state": {
        "key_pattern": "session:{session_id}",
        "ttl": 86400,  # 24 hours
        "max_entries": 10000
    },
    "user_profiles": {
        "key_pattern": "profile:{user_id}",
        "ttl": 1800,  # 30 minutes
        "max_entries": 5000
    },
    "ai_responses": {
        "key_pattern": "ai:{hash}",
        "ttl": 7200,  # 2 hours
        "max_entries": 2000
    }
}

class CacheManager:
    """Manage Redis caching for performance"""
    
    async def get_or_generate_question(self, skill: str, difficulty: str, 
                                      question_type: str) -> Question:
        """Get question from cache or generate new one"""
        cache_key = f"questions:{skill}:{difficulty}:{question_type}"
        
        # Try cache first
        cached = await redis.get(cache_key)
        if cached:
            return Question(**json.loads(cached))
        
        # Generate new question
        question = await generate_question(skill, difficulty, question_type)
        
        # Cache for future use
        await redis.setex(
            cache_key,
            CACHE_LAYERS["question_pool"]["ttl"],
            json.dumps(question.dict())
        )
        
        return question
```

### 12.2 Database Optimization

```python
# Connection pooling
MONGODB_CONFIG = {
    "maxPoolSize": 50,
    "minPoolSize": 10,
    "maxIdleTimeMS": 30000,
    "waitQueueTimeoutMS": 5000
}

# Query optimization
async def get_user_sessions_optimized(user_id: str, limit: int = 10):
    """Optimized query with projection and indexing"""
    return await mongodb.db.interview_sessions.find(
        {"user_id": user_id},
        {
            "_id": 1,
            "interview_type": 1,
            "status": 1,
            "started_at": 1,
            "overall_score": 1
        }
    ).sort("started_at", -1).limit(limit).to_list(length=limit)

# Batch operations
async def batch_update_questions(questions: List[Question]):
    """Batch update for better performance"""
    operations = [
        UpdateOne(
            {"_id": q.id},
            {"$set": q.dict()},
            upsert=True
        )
        for q in questions
    ]
    
    await mongodb.db.question_bank.bulk_write(operations)
```

### 12.3 AI Response Optimization

```python
# Parallel AI calls for faster processing
async def evaluate_multiple_answers_parallel(answers: List[Answer]):
    """Evaluate multiple answers in parallel"""
    tasks = [
        evaluate_answer(answer)
        for answer in answers
    ]
    
    return await asyncio.gather(*tasks)

# Response streaming for real-time feedback
async def stream_evaluation(answer: Answer):
    """Stream evaluation results as they're generated"""
    async for chunk in llm_service.generate_streaming(
        prompt=create_evaluation_prompt(answer)
    ):
        yield chunk

# Prompt optimization
OPTIMIZED_PROMPTS = {
    "short_evaluation": "Evaluate in 50 words or less...",
    "detailed_evaluation": "Provide comprehensive evaluation..."
}
```

### 12.4 Frontend Optimization

```javascript
// Lazy loading for report components
const PerformanceReport = lazy(() => import('./Report/PerformanceReport'))
const DifficultyChart = lazy(() => import('./Report/DifficultyChart'))

// Debounced answer submission
const debouncedSubmit = debounce(async (answer) => {
  await submitAnswer(answer)
}, 500)

// Optimistic UI updates
const submitAnswerOptimistic = async (answer) => {
  // Update UI immediately
  dispatch(addAnswer(answer))
  
  try {
    // Send to backend
    const evaluation = await api.submitAnswer(answer)
    dispatch(updateEvaluation(evaluation))
  } catch (error) {
    // Rollback on error
    dispatch(removeAnswer(answer.id))
  }
}
```

## 13. Testing Strategy

### 13.1 Unit Testing

**Backend Unit Tests (pytest)**

```python
# tests/test_adaptive_engine.py
import pytest
from services.adaptive_engine import AdaptiveEngine

class TestAdaptiveEngine:
    """Test adaptive question selection"""
    
    def test_initial_question_difficulty(self):
        """Test that initial difficulty matches declared level"""
        engine = AdaptiveEngine()
        
        # Beginner should get Easy
        question = engine.select_first_question("Python", "Beginner")
        assert question.difficulty == "Easy"
        
        # Advanced should get Hard
        question = engine.select_first_question("Python", "Advanced")
        assert question.difficulty == "Hard"
    
    def test_difficulty_increase_on_good_performance(self):
        """Test difficulty increases after good answer"""
        engine = AdaptiveEngine()
        session = create_test_session()
        
        evaluation = Evaluation(
            correctness=95,
            explanation_quality=90,
            reasoning_depth=85
        )
        
        next_difficulty = engine.adjust_difficulty(
            current="Medium",
            evaluation=evaluation,
            difficulty_curve=["Medium"]
        )
        
        assert next_difficulty == "Hard"
    
    def test_max_difficulty_shifts(self):
        """Test maximum 2 difficulty shifts per skill"""
        engine = AdaptiveEngine()
        
        # Already shifted twice
        difficulty_curve = ["Medium", "Hard", "Expert"]
        
        evaluation = Evaluation(correctness=95, explanation_quality=90, reasoning_depth=85)
        
        next_difficulty = engine.adjust_difficulty(
            current="Expert",
            evaluation=evaluation,
            difficulty_curve=difficulty_curve
        )
        
        # Should stay at Expert (max shifts reached)
        assert next_difficulty == "Expert"

# tests/test_cheating_detector.py
class TestCheatingDetector:
    """Test anti-cheating detection"""
    
    def test_tab_switch_detection(self):
        """Test tab switch counting"""
        detector = CheatingDetector()
        session_id = "test_session"
        
        for _ in range(5):
            detector.detect_tab_switch(session_id)
        
        session = get_session(session_id)
        assert session.cheating_indicators.tab_switches == 5
    
    def test_severity_calculation(self):
        """Test cheating severity levels"""
        detector = CheatingDetector()
        
        indicators = CheatingIndicators(
            tab_switches=10,
            paste_attempts=3,
            long_inactivity_count=2
        )
        
        severity = detector.calculate_severity(indicators)
        assert severity == "high"
```

**Frontend Unit Tests (Jest + React Testing Library)**

```javascript
// tests/InterviewSession.test.jsx
import { render, screen, fireEvent } from '@testing-library/react'
import InterviewSession from '../InterviewSession'

describe('InterviewSession', () => {
  test('displays question correctly', () => {
    const question = {
      question_text: "What is a closure?",
      difficulty: "Medium"
    }
    
    render(<InterviewSession question={question} />)
    expect(screen.getByText("What is a closure?")).toBeInTheDocument()
  })
  
  test('tracks tab switches', () => {
    const onTabSwitch = jest.fn()
    render(<InterviewSession onTabSwitch={onTabSwitch} />)
    
    // Simulate tab switch
    Object.defineProperty(document, 'hidden', { value: true })
    document.dispatchEvent(new Event('visibilitychange'))
    
    expect(onTabSwitch).toHaveBeenCalled()
  })
  
  test('prevents paste in code editor', () => {
    const onPasteAttempt = jest.fn()
    render(<InterviewSession onPasteAttempt={onPasteAttempt} />)
    
    const editor = screen.getByRole('textbox')
    fireEvent.paste(editor)
    
    expect(onPasteAttempt).toHaveBeenCalled()
  })
})
```

### 13.2 Integration Testing

```python
# tests/integration/test_interview_flow.py
import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_complete_interview_flow(client: AsyncClient):
    """Test complete interview from start to report"""
    
    # 1. Create profile
    profile_response = await client.post("/api/adaptive-interview/profile", json={
        "desired_role": "Software Engineer",
        "skills": [{"skill": "Python", "level": "Intermediate"}],
        "years_of_experience": 3,
        "interview_focus": ["Conceptual", "Coding"]
    })
    assert profile_response.status_code == 200
    profile_id = profile_response.json()["data"]["profile_id"]
    
    # 2. Start session
    session_response = await client.post("/api/adaptive-interview/session/start", json={
        "profile_id": profile_id,
        "interview_type": "technical"
    })
    assert session_response.status_code == 200
    session_id = session_response.json()["data"]["session_id"]
    
    # 3. Get first question
    question_response = await client.get(
        f"/api/adaptive-interview/session/{session_id}/question/next"
    )
    assert question_response.status_code == 200
    question = question_response.json()["data"]
    
    # 4. Submit answer
    answer_response = await client.post(
        f"/api/adaptive-interview/session/{session_id}/answer",
        json={
            "question_id": question["id"],
            "answer_text": "A closure is a function that captures variables...",
            "time_taken": 120
        }
    )
    assert answer_response.status_code == 200
    
    # 5. Complete interview and get report
    end_response = await client.post(
        f"/api/adaptive-interview/session/{session_id}/end"
    )
    assert end_response.status_code == 200
    
    report_response = await client.get(
        f"/api/adaptive-interview/report/{session_id}"
    )
    assert report_response.status_code == 200
    report = report_response.json()["data"]
    
    assert "overall_score" in report
    assert "skill_wise_performance" in report
    assert "interview_readiness" in report
```

### 13.3 Property-Based Testing

Property-based tests will be added during implementation based on correctness properties defined in the design.

### 13.4 Load Testing

```python
# tests/load/locustfile.py
from locust import HttpUser, task, between

class InterviewUser(HttpUser):
    wait_time = between(1, 3)
    
    def on_start(self):
        """Setup: Create profile and start session"""
        response = self.client.post("/api/adaptive-interview/profile", json={
            "desired_role": "Software Engineer",
            "skills": [{"skill": "Python", "level": "Intermediate"}],
            "years_of_experience": 3,
            "interview_focus": ["Conceptual"]
        })
        self.profile_id = response.json()["data"]["profile_id"]
        
        response = self.client.post("/api/adaptive-interview/session/start", json={
            "profile_id": self.profile_id,
            "interview_type": "technical"
        })
        self.session_id = response.json()["data"]["session_id"]
    
    @task(3)
    def get_question(self):
        """Get next question"""
        self.client.get(
            f"/api/adaptive-interview/session/{self.session_id}/question/next"
        )
    
    @task(2)
    def submit_answer(self):
        """Submit answer"""
        self.client.post(
            f"/api/adaptive-interview/session/{self.session_id}/answer",
            json={
                "question_id": "q_123",
                "answer_text": "Test answer",
                "time_taken": 60
            }
        )
    
    @task(1)
    def get_report(self):
        """Get performance report"""
        self.client.get(f"/api/adaptive-interview/report/{self.session_id}")

# Run: locust -f locustfile.py --host=http://localhost:8001
# Target: 100 concurrent users, <3s response time
```

## 14. Deployment Strategy

### 14.1 Environment Configuration

```yaml
# docker-compose.yml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8001:8001"
    environment:
      - MONGODB_URL=${MONGODB_URL}
      - REDIS_URL=${REDIS_URL}
      - GEMINI_API_KEY=${GEMINI_API_KEY}
      - ENVIRONMENT=production
    depends_on:
      - mongodb
      - redis
    restart: always
    
  mongodb:
    image: mongo:7.0
    ports:
      - "27017:27017"
    volumes:
      - mongodb_data:/data/db
    environment:
      - MONGO_INITDB_ROOT_USERNAME=${MONGO_USER}
      - MONGO_INITDB_ROOT_PASSWORD=${MONGO_PASSWORD}
    
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    command: redis-server --appendonly yes
    
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - REACT_APP_API_URL=http://localhost:8001
    depends_on:
      - backend

volumes:
  mongodb_data:
  redis_data:
```

### 14.2 CI/CD Pipeline

```yaml
# .github/workflows/deploy.yml
name: Deploy Adaptive Interview System

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          cd backend
          pip install -r requirements.txt
          pip install pytest pytest-asyncio pytest-cov
      
      - name: Run tests
        run: |
          cd backend
          pytest tests/ --cov=. --cov-report=xml
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3
  
  deploy:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
      - uses: actions/checkout@v3
      
      - name: Deploy to production
        run: |
          # Deploy commands here
          echo "Deploying to production..."
```

### 14.3 Database Migration

```python
# migrations/001_create_adaptive_interview_collections.py
async def upgrade(db):
    """Create collections and indexes for adaptive interview"""
    
    # Create collections
    await db.create_collection("interview_profiles")
    await db.create_collection("interview_sessions")
    await db.create_collection("performance_reports")
    await db.create_collection("question_bank")
    
    # Create indexes
    await db.interview_profiles.create_index("user_id", unique=True)
    await db.interview_profiles.create_index([("skills.skill", 1)])
    
    await db.interview_sessions.create_index([("user_id", 1), ("status", 1)])
    await db.interview_sessions.create_index("expires_at", expireAfterSeconds=0)
    
    await db.performance_reports.create_index([("user_id", 1), ("generated_at", -1)])
    await db.performance_reports.create_index("session_id", unique=True)
    
    await db.question_bank.create_index([("skill", 1), ("difficulty", 1), ("type", 1)])
    
    print("✓ Collections and indexes created")

async def downgrade(db):
    """Rollback migration"""
    await db.drop_collection("interview_profiles")
    await db.drop_collection("interview_sessions")
    await db.drop_collection("performance_reports")
    await db.drop_collection("question_bank")
    
    print("✓ Collections dropped")
```

## 15. Monitoring & Analytics

### 15.1 Application Monitoring

```python
# monitoring/metrics.py
from prometheus_client import Counter, Histogram, Gauge

# Metrics
interview_sessions_total = Counter(
    'interview_sessions_total',
    'Total number of interview sessions started',
    ['interview_type']
)

interview_completion_rate = Gauge(
    'interview_completion_rate',
    'Percentage of interviews completed',
    ['interview_type']
)

question_generation_duration = Histogram(
    'question_generation_duration_seconds',
    'Time taken to generate questions',
    ['skill', 'difficulty']
)

answer_evaluation_duration = Histogram(
    'answer_evaluation_duration_seconds',
    'Time taken to evaluate answers',
    ['question_type']
)

cheating_incidents = Counter(
    'cheating_incidents_total',
    'Total cheating incidents detected',
    ['severity']
)

# Usage
@router.post("/session/start")
async def start_session(request):
    interview_sessions_total.labels(
        interview_type=request.interview_type
    ).inc()
    
    # ... rest of logic
```

### 15.2 Logging Strategy

```python
# logging_config.py
import logging
from pythonjsonlogger import jsonlogger

LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "json": {
            "()": jsonlogger.JsonFormatter,
            "format": "%(asctime)s %(name)s %(levelname)s %(message)s"
        }
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "json",
            "level": "INFO"
        },
        "file": {
            "class": "logging.handlers.RotatingFileHandler",
            "filename": "logs/adaptive_interview.log",
            "maxBytes": 10485760,  # 10MB
            "backupCount": 5,
            "formatter": "json",
            "level": "DEBUG"
        }
    },
    "loggers": {
        "": {
            "handlers": ["console", "file"],
            "level": "INFO"
        },
        "services.adaptive_engine": {
            "level": "DEBUG"
        },
        "ai.llm": {
            "level": "DEBUG"
        }
    }
}

# Structured logging
logger.info(
    "Interview session started",
    extra={
        "user_id": user_id,
        "session_id": session_id,
        "interview_type": interview_type,
        "profile_skills": skills
    }
)
```

### 15.3 Analytics Dashboard

```python
# analytics/dashboard.py
async def get_system_analytics(start_date: datetime, end_date: datetime):
    """Get system-wide analytics"""
    
    db = get_database()
    
    # Total interviews
    total_interviews = await db.interview_sessions.count_documents({
        "started_at": {"$gte": start_date, "$lte": end_date}
    })
    
    # Completion rate
    completed = await db.interview_sessions.count_documents({
        "started_at": {"$gte": start_date, "$lte": end_date},
        "status": "completed"
    })
    completion_rate = (completed / total_interviews * 100) if total_interviews > 0 else 0
    
    # Average scores by interview type
    pipeline = [
        {"$match": {"generated_at": {"$gte": start_date, "$lte": end_date}}},
        {"$group": {
            "_id": "$interview_type",
            "avg_score": {"$avg": "$overall_score"},
            "count": {"$sum": 1}
        }}
    ]
    scores_by_type = await db.performance_reports.aggregate(pipeline).to_list(None)
    
    # Cheating incidents
    cheating_stats = await db.interview_sessions.aggregate([
        {"$match": {"started_at": {"$gte": start_date, "$lte": end_date}}},
        {"$group": {
            "_id": "$cheating_indicators.severity",
            "count": {"$sum": 1}
        }}
    ]).to_list(None)
    
    # Most tested skills
    skill_stats = await db.interview_profiles.aggregate([
        {"$unwind": "$skills"},
        {"$group": {
            "_id": "$skills.skill",
            "count": {"$sum": 1},
            "avg_level": {"$avg": {"$cond": [
                {"$eq": ["$skills.level", "Beginner"]}, 1,
                {"$cond": [{"$eq": ["$skills.level", "Intermediate"]}, 2, 3]}
            ]}}
        }},
        {"$sort": {"count": -1}},
        {"$limit": 10}
    ]).to_list(None)
    
    return {
        "total_interviews": total_interviews,
        "completion_rate": completion_rate,
        "scores_by_type": scores_by_type,
        "cheating_stats": cheating_stats,
        "top_skills": skill_stats
    }
```

## 16. Migration from Existing Interview System

### 16.1 Migration Strategy

The existing system has basic interview functionality in `backend/app/routers/interview.py` and `backend/app/routers/advanced_interview.py`. The adaptive interview system will coexist with these systems initially.

**Migration Phases:**

**Phase 1: Parallel Deployment (Week 1-2)**
- Deploy adaptive interview system alongside existing system
- New endpoint prefix: `/api/adaptive-interview/*`
- Existing endpoints remain unchanged: `/api/interview/*` and `/api/advanced-interview/*`
- No data migration required initially

**Phase 2: Feature Parity (Week 3-4)**
- Ensure adaptive system has all features from existing systems
- Add backward compatibility layer if needed
- Run A/B testing with subset of users

**Phase 3: Data Migration (Week 5-6)**
- Migrate historical interview data to new schema
- Convert old session format to new format
- Preserve user history and reports

**Phase 4: Deprecation (Week 7-8)**
- Mark old endpoints as deprecated
- Redirect users to new system
- Maintain old endpoints for 30 days
- Complete migration and remove old code

### 16.2 Data Migration Script

```python
# migrations/migrate_existing_interviews.py
async def migrate_interview_sessions():
    """Migrate existing interview sessions to adaptive format"""
    
    db = get_database()
    
    # Get old sessions (if they exist in a different collection)
    old_sessions = await db.old_interview_sessions.find({}).to_list(None)
    
    migrated_count = 0
    failed_count = 0
    
    for old_session in old_sessions:
        try:
            # Convert to new format
            new_session = {
                "id": old_session["_id"],
                "user_id": old_session["user_id"],
                "profile_id": None,  # Will need to create profile
                "interview_type": map_old_type_to_new(old_session.get("type", "technical")),
                "status": "completed",  # Old sessions are all completed
                "questions": convert_questions(old_session.get("questions", [])),
                "answers": convert_answers(old_session.get("answers", [])),
                "difficulty_curve": {},  # Not available in old format
                "cheating_indicators": CheatingIndicators().dict(),
                "started_at": old_session.get("started_at"),
                "completed_at": old_session.get("completed_at"),
                "expires_at": old_session.get("completed_at")
            }
            
            # Insert into new collection
            await db.interview_sessions.insert_one(new_session)
            migrated_count += 1
            
        except Exception as e:
            logger.error(f"Failed to migrate session {old_session['_id']}: {e}")
            failed_count += 1
    
    logger.info(f"Migration complete: {migrated_count} migrated, {failed_count} failed")
    
    return {
        "migrated": migrated_count,
        "failed": failed_count
    }

def map_old_type_to_new(old_type: str) -> str:
    """Map old interview types to new types"""
    mapping = {
        "technical": "technical",
        "behavioral": "soft_skills",
        "full": "mixed"
    }
    return mapping.get(old_type, "technical")
```

### 16.3 Backward Compatibility

```python
# api/compatibility.py
@router.post("/api/interview/start")
async def start_interview_legacy(request: OldInterviewStartRequest):
    """
    Legacy endpoint - redirects to adaptive interview
    Maintains backward compatibility
    """
    logger.warning("Legacy endpoint called - redirecting to adaptive interview")
    
    # Convert old request format to new format
    new_request = InterviewProfile(
        desired_role=request.role,
        skills=[
            SkillLevel(
                skill=request.role,
                level=map_experience_to_level(request.experience_level),
                priority=5
            )
        ],
        years_of_experience=map_experience_to_years(request.experience_level),
        interview_focus=["Conceptual", "Coding"]
    )
    
    # Use new adaptive system
    return await start_adaptive_interview(new_request)
```

---

## Summary

This design document provides a comprehensive blueprint for the Adaptive Mock Interview System. Key highlights:

1. **Adaptive Engine**: Dynamic difficulty adjustment based on real-time performance
2. **Professional Behavior**: Natural interviewer responses and pacing
3. **Anti-Cheating**: Multi-layered detection without disrupting user experience
4. **Comprehensive Reporting**: Actionable feedback with skill gap analysis
5. **Scalable Architecture**: Designed for 100+ concurrent interviews
6. **Performance Optimized**: Caching, parallel processing, and efficient queries
7. **Migration Ready**: Smooth transition from existing interview system

The system leverages existing infrastructure (MongoDB, Gemini AI, FastAPI) while introducing sophisticated adaptive algorithms and professional interview simulation capabilities.
