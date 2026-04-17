import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv(dotenv_path='backend/.env')
api_key = os.getenv('GEMINI_API_KEY')

genai.configure(api_key=api_key)

try:
    print("Testing with generativeai library...")
    model = genai.GenerativeModel('gemini-1.5-flash')
    response = model.generate_content("Hello")
    print(f"generativeai Success: {response.text[:20]}...")
except Exception as e:
    print(f"generativeai Error: {e}")

try:
    print("\nListing models with generativeai...")
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"- {m.name}")
except Exception as e:
    print(f"List Error: {e}")
