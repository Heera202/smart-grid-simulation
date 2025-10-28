'''import requests
import json

BASE_URL = "http://localhost"

def test_health():
    response = requests.get(f"{BASE_URL}/health")
    print("Health Check:", response.json())
    
def test_price_prediction():
    data = {
        "hour": 14,
        "day_of_week": 1,
        "month": 11,
        "temperature": 22.5,
        "load_forecast_mw": 1250.0,
        "natural_gas_price": 3.8,
        "coal_price": 2.8,
        "renewable_percentage": 0.35
        
    }
    
    response = requests.post(f"{BASE_URL}/predict/price", json=data)
    print("Price Prediction", response.json())
    
def test_laod_forecast():
    data = {
        'hours_ahead': 24,
        'include_weather': True
    }
    
    response = requests.post(f"{BASE_URL}/predict/load", josn=data)
    result = response.json()
    print("Load Forecasr - Total:", result['total_load_mw'], 'MW')
    print("Peak Load:", result['peak_load'])
    
if __name__ == '__main__':
    print("Testing smart Grid AI API....")
    test_health()
    test_price_prediction()
    test_laod_forecast()
    print("ALl tests completed!")'''
    
import requests
import json

# CORRECT BASE URL - your services run on specific ports
BASE_URL_BACKEND = "http://localhost:8000"  # FastAPI backend
BASE_URL_FRONTEND = "http://localhost:8001"  # Django frontend

def test_health():
    """Test backend health endpoint"""
    try:
        response = requests.get(f"{BASE_URL_BACKEND}/health")
        print("✅ Backend Health Check:", response.json())
    except requests.exceptions.ConnectionError:
        print("❌ Backend not running on port 8000")
    except Exception as e:
        print(f"❌ Health check failed: {e}")

def test_price_prediction():
    """Test price prediction"""
    try:
        # Use GET request with parameters (not POST with JSON)
        params = {
            "hour": 14,
            "day_of_week": 1,
            "month": 11,
            "temperature": 22.5,
            "load_forecast": 1250.0,  # Changed from load_forecast_mw
            "natural_gas_price": 3.8,
            "coal_price": 2.8,
            "renewable_percentage": 0.35
        }
        
        response = requests.get(f"{BASE_URL_BACKEND}/predict/price", params=params)
        print("✅ Price Prediction:", response.json())
    except Exception as e:
        print(f"❌ Price prediction failed: {e}")

def test_load_forecast():
    """Test load forecast"""
    try:
        # Use GET request with parameters
        params = {
            'hours': 24  # Changed from hours_ahead
        }
        
        response = requests.get(f"{BASE_URL_BACKEND}/predict/load", params=params)
        result = response.json()
        print("✅ Load Forecast - Total:", result.get('total_load_mw', 'N/A'), 'MW')
        if 'peak_load' in result:
            print("✅ Peak Load:", result['peak_load'])
        else:
            print("📊 Forecast Statistics:", result.get('statistics', 'N/A'))
    except Exception as e:
        print(f"❌ Load forecast failed: {e}")

def test_frontend():
    """Test frontend"""
    try:
        response = requests.get(f"{BASE_URL_FRONTEND}/")
        print("✅ Frontend is running")
    except requests.exceptions.ConnectionError:
        print("❌ Frontend not running on port 8001")
    except Exception as e:
        print(f"❌ Frontend test failed: {e}")

def test_all_services():
    """Test all services"""
    print("🚀 Testing Smart Grid AI API...")
    print("-" * 50)
    
    test_health()
    print()
    
    test_price_prediction()
    print()
    
    test_load_forecast()
    print()
    
    test_frontend()
    print("-" * 50)
    print("🎯 Access URLs:")
    print(f"   Backend API: {BASE_URL_BACKEND}")
    print(f"   API Documentation: {BASE_URL_BACKEND}/docs")
    print(f"   Frontend: {BASE_URL_FRONTEND}")

if __name__ == '__main__':
    test_all_services()