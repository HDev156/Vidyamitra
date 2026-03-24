print("Testing resume.py imports...")
try:
    print("1. importing ai.resume_ai")
    import ai.resume_ai
    print("2. importing utils.pdf_parser")
    import utils.pdf_parser
    print("3. importing utils.response_formatter")
    import utils.response_formatter
    print("4. importing services.youtube_service")
    import services.youtube_service
    print("5. importing services.google_service")
    import services.google_service
    print("All resume imports succeeded.")
except Exception as e:
    print(f"Error: {e}")
