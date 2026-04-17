import requests
import json

BASE_URL = "http://localhost:8000/api"

def test_upload():
    # 1. Login
    print("Logging in...")
    login_data = {"username": "final_test@example.com", "password": "FinalPass123!"}
    resp = requests.post(f"{BASE_URL}/auth/login", data=login_data)
    if resp.status_code != 200:
        print(f"Login failed: {resp.text}")
        return
    token = resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Test Unsupported Format
    print("\nTesting unsupported.txt...")
    with open("unsupported.txt", "rb") as f:
        resp = requests.post(f"{BASE_URL}/resume/upload", files={"file": f}, headers=headers)
    print(f"Status: {resp.status_code}, Response: {resp.text}")

    # 3. Test DOCX Upload
    print("\nTesting resume.docx...")
    with open("resume.docx", "rb") as f:
        resp = requests.post(f"{BASE_URL}/resume/upload", files={"file": f}, headers=headers)
    print(f"Status: {resp.status_code}")
    if resp.status_code == 200:
        print("Success! Parsed Resume Info:")
        print(json.dumps(resp.json(), indent=2))
    else:
        print(f"Failed: {resp.text}")

if __name__ == "__main__":
    test_upload()
