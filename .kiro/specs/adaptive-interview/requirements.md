# Adaptive Mock Interview System - Requirements

## Overview
An intelligent, adaptive mock interview system that dynamically adjusts question difficulty based on candidate performance, provides comprehensive skill profiling, and delivers actionable feedback with professional interviewer behavior.

## User Stories

### US-1: Pre-Interview Skill Profiling
**As a** candidate  
**I want to** provide my skill profile before the interview  
**So that** the system can tailor questions to my experience level

**Acceptance Criteria:**
1.1. System prompts for desired role (text input)
1.2. System asks for skills to be interviewed on (multi-select with custom input)
1.3. For each skill, candidate selects self-assessed level:
   - Beginner
   - Intermediate  
   - Advanced
1.4. System asks for years of experience (0-20+ range)
1.5. System asks for interview focus (multi-select):
   - Conceptual
   - Coding
   - Problem-solving
   - System design (only shown for advanced users)
1.6. Profile is stored as "Interview Profile" in database
1.7. Profile can be edited before starting interview
1.8. System validates that at least one skill is selected
1.9. System validates that interview focus matches skill levels

### US-2: Adaptive Question Engine
**As a** candidate  
**I want** questions that match my declared skill level  
**So that** the interview is appropriately challenging

**Acceptance Criteria:**
2.1. System generates initial questions based on declared level:
   - Beginner → Easy difficulty
   - Intermediate → Medium difficulty
   - Advanced → Hard difficulty
2.2. Each question includes metadata:
   - Difficulty tag (Easy/Medium/Hard/Expert)
   - Skill tag (matches declared skills)
   - Expected reasoning depth (1-5 scale)
   - Time limit (varies by difficulty)
2.3. Questions are skill-specific and relevant to declared role
2.4. System maintains question pool diversity (no repeats)
2.5. Questions align with selected interview focus areas
2.6. System generates 5-15 questions per skill based on time allocation

### US-3: Dynamic Difficulty Adjustment
**As a** candidate  
**I want** question difficulty to adapt to my performance  
**So that** I'm appropriately challenged throughout

**Acceptance Criteria:**
3.1. After each answer, system evaluates:
   - Correctness (0-100%)
   - Explanation quality (0-100%)
   - Reasoning depth (0-100%)
3.2. If answer is correct AND well-explained:
   - Increase difficulty by one level
   - Ask deeper follow-up question
   - Update confidence curve
3.3. If answer is incorrect OR poorly explained:
   - Reduce difficulty by one level (max)
   - Ask simpler or conceptual question
   - Provide subtle guidance
3.4. System maintains confidence curve to avoid sharp jumps
3.5. Maximum 2 difficulty shifts per skill
3.6. Difficulty changes are logged for report generation
3.7. System never reveals difficulty level to candidate during interview

### US-4: Technical Interview Mode
**As a** candidate  
**I want** a technical interview experience  
**So that** I can practice coding and concepts

**Acceptance Criteria:**
4.1. Mode includes concept questions + coding challenges
4.2. Candidate must explain approach before writing code
4.3. Timed environment with countdown timer
4.4. Code editor with syntax highlighting
4.5. Edge case discussion is mandatory after solution
4.6. System evaluates:
   - Approach explanation (30%)
   - Code correctness (40%)
   - Edge case handling (20%)
   - Time/space complexity awareness (10%)
4.7. Follow-up questions probe deeper understanding
4.8. System detects copy-paste and flags it

### US-5: Soft Skills Interview Mode
**As a** candidate  
**I want** behavioral interview practice  
**So that** I can improve my communication skills

**Acceptance Criteria:**
5.1. Mode includes behavioral and situational questions
5.2. System prompts for STAR method usage
5.3. Questions are role-specific and realistic
5.4. System evaluates:
   - Clarity (25%)
   - Confidence (25%)
   - Structure/STAR usage (25%)
   - Relevance and impact (25%)
5.5. AI provides neutral acknowledgements during answers
5.6. Follow-up questions probe for specifics
5.7. System detects vague answers and asks for examples
5.8. No time pressure (focus on quality)

### US-6: Mixed Interview Mode
**As a** candidate  
**I want** a comprehensive interview  
**So that** I can practice all aspects

**Acceptance Criteria:**
6.1. Mode combines technical + aptitude + soft skills
6.2. Question distribution is configurable:
   - Default: 50% technical, 30% aptitude, 20% soft skills
   - Customizable before start
6.3. Sections can be taken in any order
6.4. Each section maintains its own difficulty curve
6.5. Overall time limit applies across all sections
6.6. System provides section-wise and overall feedback

### US-7: Professional Interviewer Behavior
**As a** candidate  
**I want** realistic interviewer interactions  
**So that** I feel like I'm in a real interview

**Acceptance Criteria:**
7.1. AI acts as calm, professional interviewer
7.2. Neutral acknowledgements: "I see", "Interesting", "Go on"
7.3. Never reveals correctness immediately
7.4. Asks probing questions for advanced candidates
7.5. Provides encouragement for struggling candidates
7.6. Uses natural language, not robotic responses
7.7. Maintains professional tone throughout
7.8. Simulates thinking pauses (1-2 seconds) before follow-ups

### US-8: Anti-Cheating Detection
**As a** system administrator  
**I want** to detect potential cheating  
**So that** interview integrity is maintained

**Acceptance Criteria:**
8.1. System tracks:
   - Tab switching events
   - Long inactivity periods (>2 minutes)
   - Sudden answer length spikes
   - Copy-paste attempts
   - Suspiciously fast answers
8.2. Indicators are logged but don't auto-fail candidate
8.3. Cheating flags are included in final report
8.4. System provides severity levels:
   - Low: 1-2 minor flags
   - Medium: 3-5 flags or 1 major flag
   - High: 6+ flags or multiple major flags
8.5. Flags are explained in report with timestamps
8.6. System continues interview regardless of flags

### US-9: Comprehensive Performance Report
**As a** candidate  
**I want** detailed feedback after the interview  
**So that** I know exactly what to improve

**Acceptance Criteria:**
9.1. Report includes declared vs actual skill levels
9.2. Skill-wise performance breakdown:
   - Strengths (specific topics)
   - Weaknesses (specific topics)
   - Recommended next level
9.3. Difficulty progression chart per skill
9.4. Soft skills feedback (if applicable):
   - Clarity score (0-10)
   - Confidence score (0-10)
   - Structure score (0-10)
   - STAR method usage
9.5. Overall interview score (0-100)
9.6. Interview readiness assessment:
   - Ready
   - Almost Ready
   - Needs Practice
   - Needs Significant Improvement
9.7. Actionable next steps (3-5 specific items)
9.8. Cheating flags (if any) with severity
9.9. Time management analysis
9.10. Comparison to role benchmarks

### US-10: Interview Session Management
**As a** candidate  
**I want** to pause and resume interviews  
**So that** I can complete them at my convenience

**Acceptance Criteria:**
10.1. Candidate can pause interview at any time
10.2. Session state is saved in database
10.3. Candidate can resume within 24 hours
10.4. After 24 hours, session expires
10.5. Candidate can view past interview reports
10.6. System tracks interview history
10.7. Candidate can retake interviews with different profiles

## Technical Requirements

### TR-1: Database Schema
- Interview profiles table
- Interview sessions table
- Question bank table (with difficulty/skill tags)
- Answer evaluations table
- Performance reports table
- Cheating indicators table

### TR-2: AI Integration
- Use Google Gemini for question generation
- Use Gemini for answer evaluation
- Implement streaming responses for real-time feedback
- Cache common questions for performance

### TR-3: Performance
- Question generation: <3 seconds
- Answer evaluation: <5 seconds
- Report generation: <10 seconds
- Support concurrent interviews: 100+

### TR-4: Security
- Encrypt sensitive interview data
- Secure session tokens
- Rate limiting on API endpoints
- Input validation and sanitization

### TR-5: Monitoring
- Track interview completion rates
- Monitor AI response times
- Log all cheating indicators
- Track user satisfaction scores

## Non-Functional Requirements

### NFR-1: Usability
- Intuitive UI for profile creation
- Clear instructions at each step
- Progress indicators throughout interview
- Mobile-responsive design

### NFR-2: Reliability
- 99.5% uptime
- Graceful degradation if AI unavailable
- Auto-save every 30 seconds
- Session recovery on disconnect

### NFR-3: Scalability
- Support 1000+ concurrent interviews
- Horizontal scaling capability
- CDN for static assets
- Database connection pooling

### NFR-4: Accessibility
- WCAG 2.1 AA compliance
- Keyboard navigation support
- Screen reader compatible
- High contrast mode

## Success Metrics

1. **Engagement**: 80%+ interview completion rate
2. **Satisfaction**: 4.5+ star rating from users
3. **Accuracy**: 90%+ accuracy in skill level detection
4. **Performance**: <5 second average response time
5. **Adoption**: 500+ interviews in first month

## Out of Scope (Future Enhancements)

- Video interview recording
- Live interviewer mode (human + AI)
- Industry-specific interview templates
- Multi-language support
- Interview scheduling system
- Peer review of interview performance
- Integration with job application tracking

## Dependencies

- Google Gemini API (for AI)
- MongoDB (for data storage)
- Redis (for session management)
- WebSocket (for real-time updates)
- Frontend framework (React)

## Risks and Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| AI generates inappropriate questions | High | Content filtering + human review |
| Cheating detection false positives | Medium | Multiple indicators + manual review |
| AI response latency | Medium | Caching + fallback questions |
| Database overload | High | Connection pooling + read replicas |
| User abandons mid-interview | Low | Auto-save + resume capability |

## Timeline Estimate

- Phase 1: Pre-interview profiling (1 week)
- Phase 2: Adaptive question engine (2 weeks)
- Phase 3: Interview modes (2 weeks)
- Phase 4: Performance reporting (1 week)
- Phase 5: Testing & refinement (1 week)

**Total: 7 weeks**

## Approval

- [ ] Product Owner
- [ ] Technical Lead
- [ ] UX Designer
- [ ] QA Lead
