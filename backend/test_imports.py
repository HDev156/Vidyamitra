import sys
print("starting...")
try:
    print("importing auth...")
    from app.routers import auth
    print("importing resume...")
    from app.routers import resume
    print("importing interview...")
    from app.routers import interview
    print("importing career...")
    from app.routers import career
    print("importing job_match...")
    from app.routers import job_match
    print("importing project_ideas...")
    from app.routers import project_ideas
    print("importing career_intent...")
    from app.routers import career_intent
    print("importing advanced_interview...")
    from app.routers import advanced_interview
    print("importing internship...")
    from app.routers import internship
    print("importing ai_mentor...")
    from app.routers import ai_mentor
    print("importing adaptive_interview_profile...")
    from app.routers import adaptive_interview_profile
    print("importing ws_ai_mentor...")
    import ws_ai_mentor
    print("all imports succeeded!")
except Exception as e:
    print(f"Error: {e}")
