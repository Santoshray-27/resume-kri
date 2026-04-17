import os
from google import genai
from dotenv import load_dotenv

load_dotenv(dotenv_path='backend/.env')
api_key = os.getenv('GEMINI_API_KEY')

client = genai.Client(api_key=api_key)
model_name = 'gemini-1.5-flash'

try:
    print(f"Testing model: {model_name}")
    response = client.models.generate_content(
        model=model_name,
        contents="Hello"
    )
    print(f"Success! Response: {response.text}")
except Exception as e:
    print(f"Error with {model_name}: {e}")

model_name_2 = 'gemini-1.5-pro'
try:
    print(f"Testing model: {model_name_2}")
    response = client.models.generate_content(
        model=model_name_2,
        contents="Hello"
    )
    print(f"Success! Response: {response.text}")
except Exception as e:
    print(f"Error with {model_name_2}: {e}")
