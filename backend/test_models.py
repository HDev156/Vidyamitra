#!/usr/bin/env python3
import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure API
api_key = os.getenv('GEMINI_API_KEY')
if not api_key:
    print("❌ GEMINI_API_KEY not found in environment")
    exit(1)

print(f"✅ Using API key: {api_key[:10]}...")

genai.configure(api_key=api_key)

try:
    print("\n🔍 Listing available models...")
    available_models = []
    
    for model in genai.list_models():
        print(f"📋 Model: {model.name}")
        print(f"   Supported methods: {model.supported_generation_methods}")
        
        if 'generateContent' in model.supported_generation_methods:
            available_models.append(model.name)
            print(f"   ✅ Supports generateContent")
        else:
            print(f"   ❌ Does not support generateContent")
        print()
    
    print(f"\n🎯 Models that support generateContent: {available_models}")
    
    if available_models:
        # Test the first available model
        model_name = available_models[0]
        print(f"\n🧪 Testing model: {model_name}")
        
        model = genai.GenerativeModel(model_name)
        response = model.generate_content("Hello, this is a test. Please respond with 'Test successful!'")
        
        print(f"✅ Test response: {response.text}")
        print(f"🎉 Model {model_name} is working!")
    else:
        print("❌ No models available that support generateContent")

except Exception as e:
    print(f"❌ Error: {e}")