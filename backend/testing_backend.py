import sys
import os

# Add backend to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

def test_imports():
    """Test if all imports work"""
    print("🔍 Testing imports...")
    
    try:
        from main import app
        print("✅ main.py imports work")
    except Exception as e:
        print(f"❌ main.py import failed: {e}")
        return False
    
    try:
        from models.model_loader import ModelLoader
        print("✅ ModelLoader import works")
    except Exception as e:
        print(f"❌ ModelLoader import failed: {e}")
        return False
    
    try:
        from core.config import settings
        print("✅ Config import works")
    except Exception as e:
        print(f"❌ Config import failed: {e}")
        return False
        
    try:
        from api.routes import router
        print("✅ API routes import works")
    except Exception as e:
        print(f"❌ API routes import failed: {e}")
        return False
    
    return True

def test_model_loader():
    """Test ModelLoader functionality"""
    print("\n🤖 Testing ModelLoader...")
    
    try:
        from models.model_loader import ModelLoader
        
        # Test initialization
        loader = ModelLoader(model_path="./trained_models")
        print("✅ ModelLoader initializes")
        
        # Test model loading
        loader.load_all_models()
        print("✅ ModelLoader loads models")
        
        # Test listing models
        models = loader.list_loaded_models()
        print(f"✅ Loaded models: {models}")
        
        # Test price prediction
        features = {
            'hour': 14,
            'day_of_week': 1,
            'month': 11,
            'temperature': 22.5,
            'load_forecast': 1250.0
        }
        prediction = loader.predict_price(features)
        print(f"✅ Price prediction works: ${prediction['predicted_price']:.2f}")
        
        return True
        
    except Exception as e:
        print(f"❌ ModelLoader test failed: {e}")
        return False

def test_fastapi_app():
    """Test FastAPI app creation"""
    print("\n🚀 Testing FastAPI app...")
    
    try:
        from main import app
        
        # Check if app has required endpoints
        routes = [route.path for route in app.routes]
        required_routes = ['/', '/health', '/predict/price', '/predict/load']
        
        for route in required_routes:
            if route in routes:
                print(f"✅ Route {route} exists")
            else:
                print(f"❌ Route {route} missing")
                
        print(f"📊 Total routes: {len(routes)}")
        return True
        
    except Exception as e:
        print(f"❌ FastAPI test failed: {e}")
        return False

def test_requirements():
    """Test if requirements can be installed"""
    print("\n📦 Testing requirements...")
    
    try:
        import subprocess
        import sys
        
        # Test installing requirements
        result = subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", "backend/requirements.txt"
        ], capture_output=True, text=True, timeout=120)
        
        if result.returncode == 0:
            print("✅ Requirements install successfully")
            return True
        else:
            print(f"❌ Requirements install failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Requirements test failed: {e}")
        return False

if __name__ == "__main__":
    print("🧪 PRE-DOCKER BACKEND TEST SUITE")
    print("=" * 50)
    
    tests = [
        test_imports,
        test_model_loader, 
        test_fastapi_app,
        test_requirements
    ]
    
    passed = 0
    for test in tests:
        if test():
            passed += 1
        print("-" * 30)
    
    print(f"🎯 Test Results: {passed}/{len(tests)} passed")
    
    if passed == len(tests):
        print("✅ ALL TESTS PASSED - Ready for Docker build!")
    else:
        print("❌ Some tests failed - Fix before Docker build")