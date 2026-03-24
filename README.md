# VidyaMitra - AI-Powered Career Development Platform

VidyaMitra is a comprehensive AI-powered platform designed to empower students and professionals with career development, skill assessment, and interactive interview preparation. 

Featuring a state-of-the-art **Real-Time Voice AI Mentor** and a dynamic, premium dashboard, VidyaMitra provides a seamless, high-engagement experience for career growth.

## 🌟 Key Features

### 1. 🎙️ AI Voice Mentor (Fully Implemented)
- **Interactive Voice Chat**: Communicate naturally with the AI using real-time speech-to-text and text-to-speech.
- **Auto-Send on Silence**: Intelligent silence detection that automatically submits your voice transcript after 1.5 seconds.
- **Ultra-Low Latency**: Powered by **Deepgram** and **Cartesia** for a near-human conversational experience.
- **Context-Aware Assistance**: The mentor understands your profile, goals, and recent activity.

### 2. 📊 AI Resume Analyzer
- **ATS Scoring**: Get an objective score of how well your resume matches industry-standard scanners.
- **Skill Gap Analysis**: Identifies critical skills missing from your profile based on your target role.
- **Actionable Feedback**: Receive specific, line-by-line recommendations to improve your resume's impact.

### 3. 🎭 AI Interview Simulator
- **Role-Specific Simulations**: Practice for actual positions (e.g., SDE, Data Analyst) with adaptive questions.
- **Real-Time Evaluation**: Immediate feedback on your answers, focusing on depth, clarity, and accuracy.
- **Performance Scoring**: Track your interview readiness over time with detailed analytics.

### 4. 🗺️ AI Career Roadmap
- **Learning Paths**: Structured 3-6 month plans with specific milestones and resources.
- **Certification Guides**: Recommended professional certifications to bridge your skill gaps.

### 5. 🏢 Internship Discovery
- **Matched Opportunities**: Direct matching with verified internship opportunities based on your evolving skill profile.

## 🛠️ Tech Stack

### Backend
- **Framework**: FastAPI (Python 3.12)
- **AI Core**: Google Gemini Pro (gemini-2.5-flash)
- **Voice Stack**: Deepgram (STT), Cartesia (TTS)
- **Database**: MongoDB (User Data, Progress Tracking)

### Frontend
- **Framework**: React.js 18 with Vite
- **UI/UX**: Tailwind CSS, Shadcn/UI, Lucide Icons
- **Visuals**: WebGL Shaders, Glassmorphic Design, Spotlight Effects

## 📋 Prerequisites
- **Python 3.12+**
- **Node.js 18+**
- **Google Gemini API Key**
- **Deepgram API Key**
- **Cartesia API Key** (optional, recommended for voice)

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/HDev156/Vidyamitra.git
cd Vidyamitra
```

### 2. Backend Setup
```bash
cd backend
python3.12 -m venv venv_py312
source venv_py312/bin/activate
pip install -r requirements.txt
cp .env.example .env  # Add your API keys here
uvicorn main:app --port 8001
```

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

---

## 👥 Authors
- **Harshita Singh**

## 🙏 Special Thanks
Special thanks to the Google DeepMind team and the creators of Gemini, Deepgram, and Cartesia for the core AI infrastructure.
