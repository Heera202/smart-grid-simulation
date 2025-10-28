import requests
import json
import traceback
from django.shortcuts import render
from django.http import JsonResponse
from django.views import View
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from datetime import datetime, timedelta
import numpy as np
import requests
import json
import traceback
import math
import random
from datetime import datetime

API_BASE_URL = 'http://localhost:8000/api/v1'

class DashboardView(View):
    def get(self, request):
        """Main dashboard view"""
        try:
            print(f"🔄 Attempting to connect to backend at: {API_BASE_URL}")
            
            # Test basic backend connection first
            test_url = "http://localhost:8000/"  # Use root endpoint first
            print(f"🔄 Testing connection to: {test_url}")
            
            health_response = requests.get(test_url, timeout=10)
            print(f"✅ Backend response status: {health_response.status_code}")
            
            if health_response.status_code == 200:
                health_data = health_response.json()
                print(f"✅ Backend health data received")
            else:
                health_data = {"error": f"Backend returned {health_response.status_code}"}
                print(f"❌ Backend returned status: {health_response.status_code}")

            # Try models status endpoint (might not exist)
            try:
                models_url = f"{API_BASE_URL}/models/status"
                print(f"🔄 Attempting to get models from: {models_url}")
                models_response = requests.get(models_url, timeout=5)
                print(f"✅ Models response status: {models_response.status_code}")
                models_data = models_response.json() if models_response.status_code == 200 else {"error": "Models endpoint not available"}
            except Exception as model_error:
                print(f"❌ Models endpoint error: {model_error}")
                models_data = {"error": f"Models endpoint failed: {model_error}"}
            
            context = {
                'health': health_data,
                'models': models_data,
                'timestamp': datetime.now(),
                'health_json': json.dumps(health_data, indent=2) if health_data else '{}',
                'models_json': json.dumps(models_data, indent=2) if models_data else '{}'
            }
            
            print("✅ Successfully built context, rendering template")
            return render(request, 'dashboard.html', context)
            
        except requests.exceptions.ConnectionError as e:
            print(f"❌ Connection Error: {e}")
            context = {
                'error': f"Cannot connect to backend at {API_BASE_URL}. Make sure the backend is running on localhost:8000",
                'timestamp': datetime.now()
            }
            return render(request, 'error.html', context)
        except Exception as e:
            print(f"❌ Unexpected Error: {e}")
            print(f"Full traceback: {traceback.format_exc()}")
            context = {
                'error': f"Unexpected error: {str(e)}",
                'timestamp': datetime.now()
            }
            return render(request, 'error.html', context)

class PricePredictionView(View):
    def get(self, request):
        """Price prediction form"""
        print("🔄 Price prediction form requested")
        return render(request, 'price_prediction.html')
    
    def post(self, request):
        """Handle price prediction"""
        try:
            print("=" * 50)
            print("💰 PRICE PREDICTION REQUEST")
            print("=" * 50)
            
            print(f"🔄 POST data received: {dict(request.POST)}")
            
            # Extract form data
            data = {
                'hour': int(request.POST.get('hour', 12)),
                'day_of_week': int(request.POST.get('day_of_week', 0)),
                'month': int(request.POST.get('month', 1)),
                'temperature': float(request.POST.get('temperature', 20.0)),
                'load_forecast_mw': float(request.POST.get('load_forecast', 1000.0)),
                'natural_gas_price': float(request.POST.get('gas_price', 3.5)),
                'coal_price': float(request.POST.get('coal_price', 2.5)),
                'renewable_percentage': float(request.POST.get('renewable_pct', 0.3))
            }
            
            print(f"📤 Prepared data: {data}")
            
            # Call the backend API
            api_url = f"{API_BASE_URL}/predict/price"
            print(f"🔗 Calling backend: {api_url}")
            
            response = requests.post(api_url, json=data, timeout=10)
            
            print(f"📥 Backend response status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ SUCCESS: {result}")
                
                # Check if it's an AJAX request
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse(result)
                else:
                    # Return HTML with results
                    return render(request, 'price_prediction.html', {
                        'prediction_result': result,
                        'form_data': data
                    })
            else:
                error_msg = f'Backend returned {response.status_code}: {response.text}'
                print(f"❌ ERROR: {error_msg}")
                return JsonResponse({'error': error_msg}, status=response.status_code)
                
        except Exception as e:
            error_msg = f"Unexpected error: {e}"
            print(f"❌ UNEXPECTED ERROR: {error_msg}")
            print(f"Traceback: {traceback.format_exc()}")
            return JsonResponse({'error': error_msg}, status=500)

class LoadForecastView(View):
    def get(self, request):
        """Load forecast view"""
        try:
            print("=" * 50)
            print("🔮 LOAD FORECAST REQUEST")
            print("=" * 50)
            
            hours = int(request.GET.get('hours', 24))
            print(f"🔄 Requested forecast for {hours} hours")
            
            data = {
                'hours_ahead': hours,
                'include_weather': True
            }
            
            print(f"📤 Prepared data: {data}")
            
            # Call the backend API
            api_url = f"{API_BASE_URL}/predict/load"
            print(f"🔗 Calling backend: {api_url}")
            
            response = requests.post(api_url, json=data, timeout=10)
            
            print(f"📥 Backend response status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ SUCCESS: Received {len(result.get('forecasts', []))} forecasts")
                
                # Check if it's an AJAX request
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse(result)
                else:
                    # Return HTML with results
                    return render(request, 'load_forecast.html', {
                        'forecast_result': result,
                        'hours': hours
                    })
            else:
                error_msg = f'Backend returned {response.status_code}: {response.text}'
                print(f"❌ ERROR: {error_msg}")
                return JsonResponse({'error': error_msg}, status=response.status_code)
                
        except Exception as e:
            error_msg = f"Unexpected error: {e}"
            print(f"❌ UNEXPECTED ERROR: {error_msg}")
            print(f"Traceback: {traceback.format_exc()}")
            return JsonResponse({'error': error_msg}, status=500)

class LSTMForecastingView(View):
    def get(self, request):
        """LSTM forecasting form"""
        print("🔄 LSTM forecasting form requested")
        return render(request, 'lstm_forecasting.html')
    
    def post(self, request):
        """Handle LSTM forecasting"""
        try:
            print("=" * 50)
            print("🧠 LSTM FORECASTING REQUEST")
            print("=" * 50)
            
            data = json.loads(request.body)
            sequence_data = data.get('sequence_data', [])
            steps_ahead = data.get('steps_ahead', 24)
            
            print(f"🔄 Sequence length: {len(sequence_data)}, Steps ahead: {steps_ahead}")
            
            try:
            
                # Call the backend API
                api_url = f"{API_BASE_URL}/predict/lstm-forecasting"
                print(f"🔗 Calling backend: {api_url}")
                
                response = requests.post(api_url, json={
                    'sequence_data': sequence_data,
                    'steps_ahead': steps_ahead
                }, timeout=10)
                
                print(f"📥 Backend response status: {response.status_code}")
            
                if response.status_code == 200:
                    result = response.json()
                    print(f"✅ SUCCESS: Generated {len(result.get('predictions', []))} predictions")
                    # Ensure the response has the expected structure
                    if 'predictions' in result and len(result['predictions']) > 0:
                        return JsonResponse(result)
                    else:
                        print("⚠️ FastAPI returned empty predictions, using fallback")
                        raise Exception("Empty predictions from FastAPI")
                else:
                    print(f"❌ FastAPI returned status: {response.status_code}")
                    raise Exception(f"FastAPI status: {response.status_code}")
                        
            except Exception as api_error:
                print(f"🔄 FastAPI failed: {api_error}, using enhanced fallback")
                # Use enhanced fallback
                fallback_result = self._generate_enhanced_fallback(sequence_data, steps_ahead)
                return JsonResponse(fallback_result)
                    
        except json.JSONDecodeError as e:
            print(f"❌ JSON decode error: {e}")
            fallback_result = self._generate_enhanced_fallback([], 24)
            return JsonResponse(fallback_result)
    
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            print(f"Traceback: {traceback.format_exc()}")
            # Always return fallback data
            fallback_result = self._generate_enhanced_fallback([], 24)
            return JsonResponse(fallback_result)
        
    # ADD THIS MISSING METHOD:
    def _generate_enhanced_fallback(self, sequence_data, steps_ahead):
        """Generate realistic fallback predictions with daily patterns"""
        print("🔄 Generating enhanced fallback predictions")
        
        # Use sample data if none provided
        if not sequence_data or len(sequence_data) == 0:
            sequence_data = [1200, 1250, 1180, 1320, 1400, 1350, 1280, 1220, 1180, 1150, 1100, 1050, 1000, 980, 950, 920, 900, 950, 1100, 1250, 1400, 1500, 1450, 1350]
            print("🔄 Using sample data for fallback")
        
        historical_mean = sum(sequence_data) / len(sequence_data)
        last_value = sequence_data[-1]
        
        print(f"📊 Historical stats - Mean: {historical_mean:.1f}, Last: {last_value}")
        
        predictions = []
        for i in range(steps_ahead):
            hour_of_day = i % 24
            
            # Realistic daily electricity load pattern
            if 7 <= hour_of_day <= 9:  # Morning peak
                base_load = historical_mean * 1.3
            elif 17 <= hour_of_day <= 21:  # Evening peak
                base_load = historical_mean * 1.4
            elif 0 <= hour_of_day <= 5:  # Night low
                base_load = historical_mean * 0.7
            else:  # Normal hours
                base_load = historical_mean
            
            # Add realistic variation
            daily_pattern = 80 * math.sin((hour_of_day - 6) * math.pi / 12)  # Daily cycle
            trend_effect = 20 * math.sin(i * 0.1)  # Gentle trend
            random_noise = random.uniform(-15, 15)  # Small noise
            
            prediction = base_load + daily_pattern + trend_effect + random_noise
            
            # Ensure reasonable bounds
            prediction = max(500, min(2000, prediction))
            
            predictions.append(float(round(prediction, 2)))
        
        result = {
            'predictions': predictions,
            'steps_ahead': len(predictions),
            'model_used': False,
            'fallback_used': True,
            'timestamp': datetime.now().isoformat(),
            'note': 'Using enhanced Django fallback with realistic daily patterns'
        }
        
        print(f"✅ Enhanced fallback generated: {len(predictions)} predictions")
        print(f"📊 Prediction range: {min(predictions):.1f} - {max(predictions):.1f}")
        
        return result
        
class GridBalancingView(View):
    def get(self, request):
        """Grid balancing form"""
        print("🔄 Grid balancing form requested")
        return render(request, 'grid_balancing.html')
    
    def post(self, request):
        """Handle grid balancing"""
        try:
            print("=" * 50)
            print("⚡ GRID BALANCING REQUEST")
            print("=" * 50)
            
            data = json.loads(request.body)
            print(f"🔄 Grid data: {data}")
            
            # Call the backend API
            api_url = f"{API_BASE_URL}/predict/grid-balancing"
            print(f"🔗 Calling backend: {api_url}")
            
            response = requests.post(api_url, json=data, timeout=10)
            
            print(f"📥 Backend response status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ SUCCESS: {result}")
                return JsonResponse(result)
            else:
                error_msg = f'Backend returned {response.status_code}: {response.text}'
                print(f"❌ ERROR: {error_msg}")
                return JsonResponse({'error': error_msg}, status=response.status_code)
                
        except Exception as e:
            error_msg = f"Unexpected error: {e}"
            print(f"❌ UNEXPECTED ERROR: {error_msg}")
            print(f"Traceback: {traceback.format_exc()}")
            return JsonResponse({'error': error_msg}, status=500)

class TheftDetectionView(View):
    def get(self, request):
        """Theft detection form"""
        print("🔄 Theft detection form requested")
        return render(request, 'theft_detection.html')
    
    def post(self, request):
        """Handle theft detection"""
        try:
            print("=" * 50)
            print("🕵️ THEFT DETECTION REQUEST")
            print("=" * 50)
            
            data = json.loads(request.body)
            print(f"🔄 Customer data: {data}")
            
            # Call the backend API
            api_url = f"{API_BASE_URL}/predict/theft-detection"
            print(f"🔗 Calling backend: {api_url}")
            
            response = requests.post(api_url, json=data, timeout=10)
            
            print(f"📥 Backend response status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ SUCCESS: Theft probability: {result.get('theft_probability', 0)}")
                return JsonResponse(result)
            else:
                error_msg = f'Backend returned {response.status_code}: {response.text}'
                print(f"❌ ERROR: {error_msg}")
                return JsonResponse({'error': error_msg}, status=response.status_code)
                
        except Exception as e:
            error_msg = f"Unexpected error: {e}"
            print(f"❌ UNEXPECTED ERROR: {error_msg}")
            print(f"Traceback: {traceback.format_exc()}")
            return JsonResponse({'error': error_msg}, status=500)

class LoadSheddingView(View):
    def get(self, request):
        """Load shedding form"""
        print("🔄 Load shedding form requested")
        return render(request, 'load_shedding.html')
    
    def post(self, request):
        """Handle load shedding prediction"""
        try:
            print("=" * 50)
            print("🔌 LOAD SHEDDING REQUEST")
            print("=" * 50)
            
            data = json.loads(request.body)
            print(f"🔄 Grid conditions: {data}")
            
            # Call the backend API
            api_url = f"{API_BASE_URL}/predict/load-shedding"
            print(f"🔗 Calling backend: {api_url}")
            
            response = requests.post(api_url, json=data, timeout=10)
            
            print(f"📥 Backend response status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ SUCCESS: Shedding probability: {result.get('shedding_probability', 0)}")
                return JsonResponse(result)
            else:
                error_msg = f'Backend returned {response.status_code}: {response.text}'
                print(f"❌ ERROR: {error_msg}")
                return JsonResponse({'error': error_msg}, status=response.status_code)
                
        except Exception as e:
            error_msg = f"Unexpected error: {e}"
            print(f"❌ UNEXPECTED ERROR: {error_msg}")
            print(f"Traceback: {traceback.format_exc()}")
            return JsonResponse({'error': error_msg}, status=500)
        
class TheftDetectionAPIView(View):
    """API view for theft detection"""
    def post(self, request):
        """Handle theft detection API requests"""
        try:
            print("=" * 50)
            print("🕵️ THEFT DETECTION API REQUEST")
            print("=" * 50)
            
            # Parse JSON data
            try:
                data = json.loads(request.body)
                print(f"🔄 JSON data received: {data}")
            except json.JSONDecodeError as e:
                print(f"❌ JSON decode error: {e}")
                return JsonResponse({'error': 'Invalid JSON data'}, status=400)
            
            # Validate required fields
            required_fields = ['consumption_change', 'voltage_anomalies', 'load_factor']
            for field in required_fields:
                if field not in data:
                    return JsonResponse({'error': f'Missing required field: {field}'}, status=400)
            
            print(f"🔄 Customer data validated: {data}")
            
            # Call the backend API
            api_url = f"{API_BASE_URL}/predict/theft-detection"
            print(f"🔗 Calling backend: {api_url}")
            
            response = requests.post(api_url, json=data, timeout=10)
            
            print(f"📥 Backend response status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ SUCCESS: Theft probability: {result.get('theft_probability', 0)}")
                return JsonResponse(result)
            else:
                error_msg = f'Backend returned {response.status_code}'
                print(f"❌ ERROR: {error_msg}")
                # Use fallback instead of returning error
                fallback_result = self._fallback_theft_detection(data)
                return JsonResponse(fallback_result)
                
        except requests.exceptions.ConnectionError:
            error_msg = "Cannot connect to backend API"
            print(f"❌ CONNECTION ERROR: {error_msg}")
            fallback_result = self._fallback_theft_detection(data if 'data' in locals() else {})
            return JsonResponse(fallback_result)
        except requests.exceptions.Timeout:
            error_msg = "Backend API timeout"
            print(f"❌ TIMEOUT ERROR: {error_msg}")
            fallback_result = self._fallback_theft_detection(data if 'data' in locals() else {})
            return JsonResponse(fallback_result)
        except Exception as e:
            error_msg = f"Unexpected error: {e}"
            print(f"❌ UNEXPECTED ERROR: {error_msg}")
            print(f"Traceback: {traceback.format_exc()}")
            fallback_result = self._fallback_theft_detection(data if 'data' in locals() else {})
            return JsonResponse(fallback_result)
        
    def _generate_fallback(self, sequence_data, steps_ahead):
        """Generate fallback predictions when FastAPI is unavailable"""
        print("🔄 Generating Django-side fallback predictions")
        
        if not sequence_data or len(sequence_data) == 0:
            # Default values if no data provided
            base_value = 1000.0
            predictions = [base_value + i * 10 + (i % 24 * 5) for i in range(steps_ahead)]
        else:
            # Use the provided data to generate realistic fallback
            last_value = sequence_data[-1]
            
            # Calculate simple trend from recent data
            if len(sequence_data) > 5:
                recent = sequence_data[-5:]
                trend = sum(recent[i] - recent[i-1] for i in range(1, len(recent))) / (len(recent) - 1)
            else:
                trend = 0
            
            predictions = []
            for i in range(steps_ahead):
                # Base prediction with trend and daily seasonality
                prediction = last_value + (trend * (i + 1))
                
                # Add daily pattern (peak during day, lower at night)
                hour_effect = 50 * math.sin((i % 24) * math.pi / 12)
                prediction += hour_effect
                
                # Add some random variation
                prediction += random.uniform(-20, 20)
                
                predictions.append(float(round(prediction, 2)))
        
        return {
            'predictions': predictions,
            'steps_ahead': steps_ahead,
            'model_used': False,
            'fallback_used': True,
            'timestamp': datetime.now().isoformat(),
            'note': 'Using Django fallback - FastAPI backend unavailable'
        }
    def _fallback_theft_detection(self, data):
        """Fallback theft detection when backend is unavailable"""
        print("🔄 Using fallback theft detection")
        
        consumption_change = abs(data.get('consumption_change', 0))
        voltage_anomalies = data.get('voltage_anomalies', 0)
        load_factor = data.get('load_factor', 0.7)
        neighbor_correlation = data.get('neighbor_correlation', 0.5)
        usage_pattern_change = data.get('usage_pattern_change', 0.2)
        payment_delinquency = data.get('payment_delinquency', 0)
        
        # Calculate theft probability using multiple factors
        consumption_effect = min(1.0, consumption_change * 0.8 / 100)  # Convert percentage to decimal
        voltage_effect = min(1.0, voltage_anomalies * 0.3)
        load_factor_effect = max(0, (0.5 - load_factor) * 2)  # Lower load factor = higher risk
        neighbor_effect = max(0, (0.5 - neighbor_correlation) * 1.5)  # Lower correlation = higher risk
        pattern_effect = usage_pattern_change * 0.4
        payment_effect = min(1.0, payment_delinquency * 0.2)
        
        theft_prob = min(1.0, 
            consumption_effect + 
            voltage_effect + 
            load_factor_effect + 
            neighbor_effect + 
            pattern_effect + 
            payment_effect
        )
        
        # Determine risk level
        if theft_prob > 0.7:
            risk_level = "HIGH"
            action = "Immediate investigation required"
        elif theft_prob > 0.4:
            risk_level = "MEDIUM"
            action = "Schedule inspection"
        else:
            risk_level = "LOW"
            action = "Normal monitoring"
        
        result = {
            'theft_probability': float(theft_prob),
            'risk_level': risk_level,
            'model_used': False,
            'recommended_action': action,
            'fallback_used': True,
            'timestamp': datetime.now().isoformat()
        }
        
        print(f"✅ Fallback result: {result}")
        return result

class BatchTheftDetectionView(View):
    def post(self, request):
        """Handle batch customer theft detection"""
        try:
            print("=" * 50)
            print("📊 BATCH THEFT DETECTION REQUEST")
            print("=" * 50)
            
            data = json.loads(request.body)
            customer_data = data.get('customer_data', [])
            
            print(f"🔄 Processing {len(customer_data)} customers")
            
            alerts = []
            high_risk_count = 0
            
            for customer in customer_data:
                # Use fallback for each customer in batch
                fallback_result = self._fallback_theft_detection(customer)
                alert_data = {
                    'customer_id': customer.get('id', 'unknown'),
                    'theft_probability': fallback_result['theft_probability'],
                    'risk_level': fallback_result['risk_level'],
                    'recommended_action': fallback_result['recommended_action'],
                    'model_used': False
                }
                
                alerts.append(alert_data)
                if alert_data['risk_level'] == 'HIGH':
                    high_risk_count += 1
            
            result = {
                'alerts': alerts,
                'high_risk_customers': high_risk_count,
                'total_customers': len(alerts),
                'model_used': False,
                'timestamp': datetime.now().isoformat()
            }
            
            print(f"✅ SUCCESS: Processed {len(alerts)} customers, {high_risk_count} high risk")
            return JsonResponse(result, status=200)
            
        except Exception as e:
            error_msg = f"Unexpected error: {e}"
            print(f"❌ UNEXPECTED ERROR: {error_msg}")
            print(f"Traceback: {traceback.format_exc()}")
            return JsonResponse({'error': error_msg}, status=500)
    
    def _fallback_theft_detection(self, customer):
        """Fallback for batch processing"""
        consumption_change = abs(customer.get('consumption_change', 0))
        voltage_anomalies = customer.get('voltage_anomalies', 0)
        load_factor = customer.get('load_factor', 0.7)
        neighbor_correlation = customer.get('neighbor_correlation', 0.5)
        
        theft_prob = min(1.0, 
            (consumption_change * 0.8 / 100) + 
            (voltage_anomalies * 0.3) + 
            max(0, (0.5 - load_factor) * 2) + 
            max(0, (0.5 - neighbor_correlation) * 1.5)
        )
        
        if theft_prob > 0.7:
            risk_level = "HIGH"
            action = "Immediate investigation required"
        elif theft_prob > 0.4:
            risk_level = "MEDIUM"
            action = "Schedule inspection"
        else:
            risk_level = "LOW"
            action = "Normal monitoring"
        
        return {
            'theft_probability': float(theft_prob),
            'risk_level': risk_level,
            'recommended_action': action
        }
class GridOptimizationView(View):
    def get(self, request):
        """Grid optimization form"""
        print("🔄 Grid optimization form requested")
        return render(request, 'grid_optimization.html')
    
    def post(self, request):
        """Handle grid optimization"""
        try:
            print("=" * 50)
            print("🔄 GRID OPTIMIZATION REQUEST")
            print("=" * 50)
            
            data = json.loads(request.body)
            print(f"🔄 Optimization data: {data}")
            
            # Call the backend API
            api_url = f"{API_BASE_URL}/optimize/grid"
            print(f"🔗 Calling backend: {api_url}")
            
            response = requests.post(api_url, json=data, timeout=10)
            
            print(f"📥 Backend response status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ SUCCESS: Optimization completed")
                return JsonResponse(result)
            else:
                error_msg = f'Backend returned {response.status_code}: {response.text}'
                print(f"❌ ERROR: {error_msg}")
                return JsonResponse({'error': error_msg}, status=response.status_code)
                
        except Exception as e:
            error_msg = f"Unexpected error: {e}"
            print(f"❌ UNEXPECTED ERROR: {error_msg}")
            print(f"Traceback: {traceback.format_exc()}")
            return JsonResponse({'error': error_msg}, status=500)
        
# API Health Check View
class HealthCheckView(View):
    def get(self, request):
        """API health check"""
        try:
            response = requests.get(f"{API_BASE_URL}/health", timeout=5)
            return JsonResponse(response.json(), status=response.status_code)
        except Exception as e:
            return JsonResponse({'error': str(e), 'status': 'unhealthy'}, status=500)

# Model Status View
class ModelStatusView(View):
    def get(self, request):
        """Model status check"""
        try:
            response = requests.get(f"{API_BASE_URL}/models/status", timeout=5)
            return JsonResponse(response.json(), status=response.status_code)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

# Fallback views for when backend is not available
class FallbackPricePredictionView(View):
    def post(self, request):
        """Fallback price prediction when backend is down"""
        try:
            data = json.loads(request.body)
            
            # Simple fallback calculation
            base_price = 50.0
            hour = data.get('hour', 12)
            is_peak = 8 <= hour <= 20
            temperature = data.get('temperature', 20.0)
            load_forecast = data.get('load_forecast_mw', 1000.0)
            
            # Simple rule-based prediction
            peak_multiplier = 1.3 if is_peak else 0.8
            temp_effect = 1.0 + (abs(temperature - 20) / 50)  # Temperature effect
            load_effect = 0.8 + (load_forecast / 2000)  # Load effect
            
            predicted_price = base_price * peak_multiplier * temp_effect * load_effect
            predicted_price += np.random.normal(0, 5)  # Add some noise
            
            result = {
                'predicted_price': round(max(10, predicted_price), 2),
                'confidence': 0.7,
                'currency': 'USD',
                'unit': 'MWh',
                'model_used': False,
                'fallback': True,
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(result)
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

class FallbackLoadForecastView(View):
    def post(self, request):
        """Fallback load forecast when backend is down"""
        try:
            data = json.loads(request.body)
            hours_ahead = data.get('hours_ahead', 24)
            
            forecasts = []
            current_time = datetime.now()
            
            for hour in range(hours_ahead):
                forecast_time = current_time + timedelta(hours=hour)
                
                # Simple rule-based forecasting
                base_load = 1200.0
                hour_effect = 300.0 * np.sin((forecast_time.hour - 6) * np.pi / 12)
                weekend_effect = -200.0 if forecast_time.weekday() >= 5 else 0.0
                seasonal_effect = 100.0 * np.sin((forecast_time.month - 1) * np.pi / 6)
                
                predicted_load = base_load + hour_effect + weekend_effect + seasonal_effect
                predicted_load += np.random.normal(0, 50)
                
                forecasts.append({
                    'timestamp': forecast_time.isoformat(),
                    'load_mw': max(500.0, float(predicted_load)),
                    'confidence': 0.7
                })
            
            result = {
                'forecasts': forecasts,
                'model_used': False,
                'fallback': True,
                'total_load_mw': sum(f['load_mw'] for f in forecasts),
                'peak_load': max(forecasts, key=lambda x: x['load_mw'])
            }
            
            return JsonResponse(result)
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)