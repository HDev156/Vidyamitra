"""
Data models for Adaptive Mock Interview System
"""
from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class SkillLevelEnum(str, Enum):
    """Skill proficiency levels"""
    BEGINNER = "Beginner"
    INTERMEDIATE = "Intermediate"
    ADVANCED = "Advanced"


class DifficultyEnum(str, Enum):
    """Question difficulty levels"""
    EASY = "Easy"
    MEDIUM = "Medium"
    HARD = "Hard"
    EXPERT = "Expert"


class InterviewTypeEnum(str, Enum):
    """Interview mode types"""
    TECHNICAL = "technical"
    SOFT_SKILLS = "soft_skills"
    MIXED = "mixed"


class SessionStatusEnum(str, Enum):
    """Interview session status"""
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    EXPIRED = "expired"


class QuestionTypeEnum(str, Enum):
    """Question types"""
    CONCEPTUAL = "conceptual"
    CODING = "coding"
    BEHAVIORAL = "behavioral"
    SITUATIONAL = "situational"
    APTITUDE = "aptitude"


class ReadinessEnum(str, Enum):
    """Interview readiness levels"""
    READY = "Ready"
    ALMOST_READY = "Almost Ready"
    NEEDS_PRACTICE = "Needs Practice"
    NEEDS_SIGNIFICANT_IMPROVEMENT = "Needs Significant Improvement"


class SeverityEnum(str, Enum):
    """Cheating severity levels"""
    NONE = "none"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


# ============================================================================
# Profile Models
# ============================================================================

class SkillLevel(BaseModel):
    """Individual skill with proficiency level"""
    skill: str = Field(..., min_length=1, max_length=100)
    level: SkillLevelEnum
    priority: int = Field(default=3, ge=1, le=5)

    class Config:
        use_enum_values = True


class InterviewProfile(BaseModel):
    """User's interview profile with skills and preferences"""
    id: Optional[str] = None
    user_id: str
    desired_role: str = Field(..., min_length=1, max_length=200)
    skills: List[SkillLevel] = Field(..., min_items=1)
    years_of_experience: int = Field(..., ge=0, le=50)
    interview_focus: List[str] = Field(..., min_items=1)
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    @validator('interview_focus')
    def validate_interview_focus(cls, v, values):
        """Validate interview focus matches skill levels"""
        valid_focus = ["Conceptual", "Coding", "Problem-solving", "System design"]
        for focus in v:
            if focus not in valid_focus:
                raise ValueError(f"Invalid interview focus: {focus}")
        
        # System design only for advanced users
        if "System design" in v:
            skills = values.get('skills', [])
            has_advanced = any(s.level == SkillLevelEnum.ADVANCED for s in skills)
            if not has_advanced:
                raise ValueError("System design requires at least one Advanced skill")
        
        return v

    class Config:
        use_enum_values = True


# ============================================================================
# Question & Answer Models
# ============================================================================

class Question(BaseModel):
    """Interview question with metadata"""
    id: Optional[str] = None
    skill: str
    difficulty: DifficultyEnum
    type: QuestionTypeEnum
    question_text: str = Field(..., min_length=10)
    expected_topics: List[str] = Field(default_factory=list)
    time_limit: int = Field(..., gt=0)  # seconds
    reasoning_depth: int = Field(..., ge=1, le=5)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    hints: List[str] = Field(default_factory=list)
    evaluation_criteria: List[str] = Field(default_factory=list)

    class Config:
        use_enum_values = True


class Evaluation(BaseModel):
    """Answer evaluation scores and feedback"""
    correctness: float = Field(..., ge=0, le=100)
    explanation_quality: float = Field(..., ge=0, le=100)
    reasoning_depth: float = Field(..., ge=0, le=100)
    technical_accuracy: Optional[float] = Field(None, ge=0, le=100)
    clarity: Optional[float] = Field(None, ge=0, le=100)
    confidence: Optional[float] = Field(None, ge=0, le=100)
    structure: Optional[float] = Field(None, ge=0, le=100)
    feedback: str
    next_difficulty: DifficultyEnum
    follow_up_question: Optional[str] = None

    class Config:
        use_enum_values = True


class Answer(BaseModel):
    """Candidate's answer to a question"""
    question_id: str
    answer_text: str = Field(..., min_length=1, max_length=10000)
    code_solution: Optional[str] = Field(None, max_length=10000)
    approach_explanation: Optional[str] = Field(None, max_length=5000)
    time_taken: int = Field(..., ge=0)  # seconds
    submitted_at: datetime
    evaluation: Optional[Evaluation] = None


# ============================================================================
# Cheating Detection Models
# ============================================================================

class CheatingIndicators(BaseModel):
    """Tracking potential cheating behaviors"""
    tab_switches: int = Field(default=0, ge=0)
    long_inactivity_count: int = Field(default=0, ge=0)
    paste_attempts: int = Field(default=0, ge=0)
    suspiciously_fast_answers: int = Field(default=0, ge=0)
    severity: SeverityEnum = SeverityEnum.NONE

    class Config:
        use_enum_values = True


class CheatingFlag(BaseModel):
    """Individual cheating incident"""
    type: str
    severity: SeverityEnum
    timestamp: datetime
    description: str

    class Config:
        use_enum_values = True


# ============================================================================
# Session Models
# ============================================================================

class InterviewSession(BaseModel):
    """Active interview session state"""
    id: Optional[str] = None
    user_id: str
    profile_id: str
    interview_type: InterviewTypeEnum
    status: SessionStatusEnum = SessionStatusEnum.ACTIVE
    current_question_index: int = Field(default=0, ge=0)
    questions: List[Question] = Field(default_factory=list)
    answers: List[Answer] = Field(default_factory=list)
    difficulty_curve: Dict[str, List[str]] = Field(default_factory=dict)
    cheating_indicators: CheatingIndicators = Field(default_factory=CheatingIndicators)
    started_at: Optional[datetime] = None
    paused_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    resume_token: Optional[str] = None

    class Config:
        use_enum_values = True


# ============================================================================
# Report Models
# ============================================================================

class SkillPerformance(BaseModel):
    """Performance analysis for a specific skill"""
    strengths: List[str] = Field(default_factory=list)
    weaknesses: List[str] = Field(default_factory=list)
    recommended_level: str
    score: float = Field(..., ge=0, le=100)


class SoftSkillsFeedback(BaseModel):
    """Soft skills evaluation"""
    clarity: float = Field(..., ge=0, le=10)
    confidence: float = Field(..., ge=0, le=10)
    structure: float = Field(..., ge=0, le=10)
    star_usage: str  # "excellent", "good", "needs_improvement"


class TimeManagement(BaseModel):
    """Time management analysis"""
    total_time: int  # seconds
    avg_time_per_question: float
    questions_rushed: int = 0
    questions_overtime: int = 0


class PerformanceReport(BaseModel):
    """Comprehensive interview performance report"""
    id: Optional[str] = None
    session_id: str
    user_id: str
    declared_skills: Dict[str, str]
    actual_skill_levels: Dict[str, str]
    skill_wise_performance: Dict[str, SkillPerformance]
    difficulty_progression: Dict[str, List[str]]
    soft_skills_feedback: Optional[SoftSkillsFeedback] = None
    overall_score: float = Field(..., ge=0, le=100)
    interview_readiness: ReadinessEnum
    next_steps: List[str] = Field(default_factory=list)
    cheating_flags: List[CheatingFlag] = Field(default_factory=list)
    time_management: TimeManagement
    generated_at: Optional[datetime] = None

    class Config:
        use_enum_values = True


# ============================================================================
# Request/Response Models
# ============================================================================

class ProfileCreateRequest(BaseModel):
    """Request to create interview profile"""
    desired_role: str = Field(..., min_length=1, max_length=200)
    skills: List[SkillLevel] = Field(..., min_items=1)
    years_of_experience: int = Field(..., ge=0, le=50)
    interview_focus: List[str] = Field(..., min_items=1)


class SessionStartRequest(BaseModel):
    """Request to start interview session"""
    profile_id: str
    interview_type: InterviewTypeEnum
    config: Optional[Dict[str, Any]] = Field(default_factory=dict)

    class Config:
        use_enum_values = True


class AnswerSubmitRequest(BaseModel):
    """Request to submit answer"""
    question_id: str
    answer_text: str = Field(..., min_length=1, max_length=10000)
    code_solution: Optional[str] = Field(None, max_length=10000)
    approach_explanation: Optional[str] = Field(None, max_length=5000)
    time_taken: int = Field(..., ge=0)
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


class TrackingEventRequest(BaseModel):
    """Request to track user activity"""
    event_type: str
    timestamp: datetime
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)
