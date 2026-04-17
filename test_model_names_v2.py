import os
from google import genai
from dotenv import load_dotenv

load_dotenv(dotenv_path='backend/.env')
api_key = os.getenv('GEMINI_API_KEY')

client = genai.Client(api_key=api_key)

models_to_test = [
    'gemini-1.5-flash',
    'gemini-1.5-flash-latest',
    'gemini-1.5-pro',
    'gemini-1.5-pro-latest',
    'gemini-pro',
    'models/gemini-1.5-flash',
    'models/gemini-1.5-pro'
]

for model_name in models_to_test:
    try:
        print(f"Testing model: {model_name}")
        response = client.models.generate_content(
            model=model_name,
            contents="Hello"
        )
        print(f"Success! model {model_name} works!")
        break
    except Exception as e:
        print(f"Error with {model_name}: {e}")
