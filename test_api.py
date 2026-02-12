import requests

def test_api():
    url = "http://127.0.0.1:5000/api/predict"
    payload = {
        "speed": 10,
        "angle": 10
    }
    
    try:
        response = requests.post(url, json=payload)
        print(f"Status Code: {response.status_code}")
        print(f"Response Body: {response.json()}")
    except Exception as e:
        print(f"❌ API Test failed: {e}")

if __name__ == "__main__":
    test_api()
