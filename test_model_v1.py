import os
from google import genai
from dotenv import load_dotenv

load_dotenv(dotenv_path='backend/.env')
api_key = os.getenv('GEMINI_API_KEY')

# Try explicitly setting api_version if possible (genai 0.2.0 might not support this exactly the same way)
try:
    print("Testing with default client...")
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(model='gemini-1.5-flash', contents="Hello")
    print(f"Default Success: {response.text[:20]}...")
except Exception as e:
    print(f"Default Error: {e}")

try:
    print("\nTesting with v1 instead of v1beta...")
    # Some versions of google-genai allow passing http_options or similar
    # In 0.2.0 it might be different. Let's try to find out.
    client_v1 = genai.Client(api_key=api_key, http_options={'api_version': 'v1'})
    response = client_v1.models.generate_content(model='gemini-1.5-flash', contents="Hello")
    print(f"v1 Success: {response.text[:20]}...")
except Exception as e:
    print(f"v1 Error: {e}")
