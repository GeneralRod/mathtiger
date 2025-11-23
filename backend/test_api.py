"""
Quick test script om te controleren of de API werkt
"""
import requests
import json

BASE_URL = "http://localhost:8000/api"

def test_api():
    """Test alle belangrijke API endpoints"""
    print("Testing API endpoints...\n")
    
    # Test 1: Get students
    print("1. Testing GET /api/students...")
    try:
        response = requests.get(f"{BASE_URL}/students")
        if response.status_code == 200:
            students = response.json()
            print(f"   ✓ Success! Found {len(students)} students")
            if students:
                print(f"   First student: {students[0].get('naam', 'N/A')} (ID: {students[0].get('id', 'N/A')})")
        else:
            print(f"   ✗ Failed with status {response.status_code}")
            print(f"   Response: {response.text}")
    except requests.exceptions.ConnectionError:
        print("   ✗ Connection Error! Backend is not running.")
        print("   Start backend with: uvicorn app.main:app --reload --port 8000")
        return False
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False
    
    # Test 2: Create exercise session
    print("\n2. Testing POST /api/exercises/session...")
    try:
        response = requests.post(
            f"{BASE_URL}/exercises/session",
            json={
                "leerling_id": 1,
                "aantal_oefeningen": 5,
                "oefening_type": None,
                "sessie_lengte_minuten": 10
            }
        )
        if response.status_code == 200:
            exercises = response.json()
            print(f"   ✓ Success! Generated {len(exercises)} exercises")
        else:
            print(f"   ✗ Failed with status {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    # Test 3: Get teacher dashboard
    print("\n3. Testing GET /api/teacher/class/1/help-needed...")
    try:
        response = requests.get(f"{BASE_URL}/teacher/class/1/help-needed")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✓ Success! Dashboard data received")
        else:
            print(f"   ✗ Failed with status {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    # Test 4: Get rekenmuur
    print("\n4. Testing GET /api/rekenmuur/student/1...")
    try:
        response = requests.get(f"{BASE_URL}/rekenmuur/student/1")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✓ Success! Rekenmuur data received")
        else:
            print(f"   ✗ Failed with status {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    print("\n" + "="*50)
    print("API Test Complete!")
    print("="*50)
    print("\nAls alle tests slagen, zou de frontend moeten werken.")
    print("Als tests falen, check:")
    print("  1. Backend draait op http://localhost:8000")
    print("  2. Database is geïnitialiseerd (run seed_test_data.py)")
    print("  3. Alle dependencies zijn geïnstalleerd")
    
    return True

if __name__ == "__main__":
    test_api()

