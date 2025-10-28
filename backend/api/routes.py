from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import json
from typing import List, Dict, Any

from .schemas import (
    PricePredictionRequest, PricePredictionResponse,
    LoadForecastRequest, LoadForecastResponse,
    GridOptimizationRequest, GridOptimizationResponse,
    TheftDetectionRequest, TheftDetectionResponse,
    HealthResponse,
    LoadSheddingRequest, LoadSheddingResponse,
    LSTMForecastRequest, LSTMForecastResponse
)
from .schemas import GridBalancingRequest, GridBalancingResponse
from models.model_loader import ModelLoader

router = APIRouter()

# Dependency to get model loader
def get_model_loader() -> ModelLoader:
    return ModelLoader()

@router.get("/health", response_model=HealthResponse)
async def health_check(model_loader: ModelLoader = Depends(get_model_loader)):
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now(),
        "models": {
            name: "loaded" if model is not None else "not_loaded"
            for name, model in model_loader.models.items()
        },
        "version": "2.0.0"
    }

@router.post("/predict/price", response_model=PricePredictionResponse)
async def predict_price(
    request: PricePredictionRequest,
    model_loader: ModelLoader = Depends(get_model_loader)
):
    """Predict electricity prices using AI model"""
    try:
        print("💰 Price prediction endpoint called")
        print(f"Request data: {request.dict()}")
        
        # Prepare features
        features = {
            'timestamp': request.timestamp or datetime.now(),
            'hour': request.hour,
            'day_of_week': request.day_of_week,
            'month': request.month,
            'temperature': request.temperature,
            'load_forecast_mw': request.load_forecast_mw,
            'natural_gas_price': request.natural_gas_price or 3.5,
            'coal_price': request.coal_price or 2.5,
            'renewable_effect': request.renewable_percentage or 0.3,
            'is_peak_hour': 8 <= request.hour <= 20,
            'demand_pressure': min(request.load_forecast_mw / 2000, 1.0)
        }
        
        print(f"Prepared features: {features}")
        
        # Get prediction - handle case where method might not exist
        if hasattr(model_loader, 'predict_price'):
            result = model_loader.predict_price(features)
            print(f"Model prediction result: {result}")
        else:
            # Fallback prediction
            print("⚠ Using fallback price prediction")
            base_price = 50.0
            hour_multiplier = 1.2 if 8 <= request.hour <= 20 else 0.8
            temp_effect = max(0.8, min(1.5, request.temperature / 20.0))
            
            predicted_price = base_price * hour_multiplier * temp_effect
            predicted_price += np.random.uniform(-5, 5)
            
            result = {
                'predicted_price': round(predicted_price, 2),
                'confidence': 0.85,
                'currency': 'USD',
                'unit': 'MWh',
                'model_used': False,
                'timestamp': features['timestamp']
            }
            print(f"Fallback prediction result: {result}")
        
        return PricePredictionResponse(
            predicted_price=result['predicted_price'],
            confidence=result['confidence'],
            currency=result['currency'],
            unit=result['unit'],
            model_used=result['model_used'],
            timestamp=result['timestamp'],
            features_used=features
        )
        
    except Exception as e:
        print(f"❌ Price prediction error: {e}")
        import traceback
        print(f"Full traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Price prediction failed: {str(e)}")
    


@router.post("/predict/load", response_model=LoadForecastResponse)
async def predict_load(
    request: LoadForecastRequest,
    model_loader: ModelLoader = Depends(get_model_loader)
):
    """Predict load forecast using AI models"""
    try:
        print("🔮 Load forecasting endpoint called")
        
        # Use the enhanced ModelLoader method if available, otherwise use fallback
        if hasattr(model_loader, 'predict_load_forecasting'):
            forecasts_data = model_loader.predict_load_forecasting(request.hours_ahead)
        else:
            # Fallback implementation
            forecasts_data = []
            current_time = datetime.now()
            
            for hour in range(request.hours_ahead):
                forecast_time = current_time + timedelta(hours=hour)
                
                # Simple fallback prediction
                base_load = 1200
                hour_effect = 300 * np.sin((forecast_time.hour - 6) * np.pi / 12)
                weekend_effect = -200 if forecast_time.weekday() >= 5 else 0
                seasonal_effect = 100 * np.sin((forecast_time.month - 1) * np.pi / 6)
                
                predicted_load = base_load + hour_effect + weekend_effect + seasonal_effect
                predicted_load += np.random.normal(0, 50)
                
                forecasts_data.append({
                    'timestamp': forecast_time.isoformat(),
                    'load_mw': float(predicted_load),
                    'confidence': 0.85
                })
        
        # Calculate totals
        total_load_mw = sum(item['load_mw'] for item in forecasts_data)
        
        # Find peak load
        peak_item = max(forecasts_data, key=lambda x: x['load_mw'])
        peak_load = {
            'timestamp': peak_item['timestamp'],
            'load_mw': peak_item['load_mw']
        }
        
        # Convert to the format expected by LoadForecastResponse
        forecasts = []
        for item in forecasts_data:
            forecasts.append({
                'timestamp': item['timestamp'],
                'load_mw': item['load_mw']
            })
        
        return LoadForecastResponse(
            forecasts=forecasts,
            model_used="load_forecasting_model",
            total_load_mw=total_load_mw,
            peak_load=peak_load
        )
        
    except Exception as e:
        print(f"❌ Load prediction error: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Load prediction failed: {str(e)}")

# ===== NEW ROUTES FOR ADDITIONAL MODELS =====

@router.post("/predict/lstm-forecasting", response_model=LSTMForecastResponse)
async def predict_lstm_forecasting(
    request: LSTMForecastRequest,  # Use the request model instead of individual params
    model_loader: ModelLoader = Depends(get_model_loader)
):
    """Predict using LSTM model for time series forecasting"""
    try:
        print("🧠 LSTM forecasting endpoint called")
        print(f"Sequence data: {request.sequence_data[:5]}... (length: {len(request.sequence_data)})")
        print(f"Steps ahead: {request.steps_ahead}")
        
        if hasattr(model_loader, 'predict_lstm_forecasting'):
            predictions = model_loader.predict_lstm_forecasting(request.sequence_data, request.steps_ahead)
        else:
            # Fallback implementation
            last_value = request.sequence_data[-1] if request.sequence_data else 1000.0
            trend = np.mean(np.diff(request.sequence_data[-5:])) if len(request.sequence_data) > 5 else 0
            
            predictions = []
            for i in range(request.steps_ahead):
                prediction = last_value + trend * (i + 1) + np.random.normal(0, 10)
                predictions.append(float(prediction))
        
        return LSTMForecastResponse(
            predictions=predictions,
            steps_ahead=request.steps_ahead,
            model_used=hasattr(model_loader, 'predict_lstm_forecasting'),
            timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        print(f"❌ LSTM forecasting error: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"LSTM forecasting failed: {str(e)}")
    


@router.post("/predict/grid-balancing", response_model=GridBalancingResponse)
async def predict_grid_balancing(
    request: GridBalancingRequest,
    model_loader: ModelLoader = Depends(get_model_loader)
):
    """Predict grid balancing recommendations"""
    try:
        print("⚡ Grid balancing endpoint called")
        
        # Convert request to dict for model loader
        grid_data = {
            'renewable_generation': request.renewable_generation,
            'load_demand': request.load_demand,
            'grid_frequency': request.grid_frequency,
            'voltage_level': request.voltage_level,
            'battery_soc': request.battery_soc,
            'hour': request.hour,
            'is_peak_hour': request.is_peak_hour
        }
        
        print(f"Grid data: {grid_data}")
        
        result = model_loader.predict_grid_balancing(grid_data)
        
        return GridBalancingResponse(**result)
        
    except Exception as e:
        print(f"❌ Grid balancing error: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Grid balancing failed: {str(e)}")
    
@router.post("/predict/theft-detection")
async def predict_theft_detection(
    customer_data: Dict[str, Any],
    model_loader: ModelLoader = Depends(get_model_loader)
):
    """Detect electricity theft using AI model"""
    try:
        print("🕵️ Theft detection endpoint called")
        print(f"Customer data: {customer_data}")
        
        if hasattr(model_loader, 'predict_theft_detection'):
            result = model_loader.predict_theft_detection(customer_data)
        else:
            # Fallback implementation
            consumption_change = abs(customer_data.get('consumption_change', 0))
            voltage_anomalies = customer_data.get('voltage_anomalies', 0)
            
            theft_prob = min(1.0, consumption_change * 0.5 + voltage_anomalies * 0.3)
            
            result = {
                'theft_probability': float(theft_prob),
                'risk_level': 'HIGH' if theft_prob > 0.7 else 'MEDIUM' if theft_prob > 0.4 else 'LOW',
                'model_used': False,
                'recommended_action': 'Investigate' if theft_prob > 0.7 else 'Monitor'
            }
        
        return result
        
    except Exception as e:
        print(f"❌ Theft detection error: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Theft detection failed: {str(e)}")  


@router.post("/predict/load-shedding", response_model=LoadSheddingResponse)
async def predict_load_shedding(
    request: LoadSheddingRequest,
    model_loader: ModelLoader = Depends(get_model_loader)
):
    """Predict load shedding probability using AI model"""
    try:
        print("🔌 Load shedding prediction endpoint called")
        print(f"Grid conditions: {request.dict()}")
        
        # Convert to dict for the model
        grid_conditions = request.dict()
        
        # Use the ModelLoader method if available
        if hasattr(model_loader, 'predict_load_shedding'):
            result = model_loader.predict_load_shedding(grid_conditions)
            print(f"✅ Load shedding prediction successful: {result}")
        else:
            # Fallback implementation
            print("⚠️ Using fallback load shedding prediction")
            result = _fallback_load_shedding(grid_conditions)
        
        return LoadSheddingResponse(**result)
        
    except Exception as e:
        print(f"❌ Load shedding prediction error: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Load shedding prediction failed: {str(e)}")
 
            
@router.post("/optimize/grid", response_model=GridOptimizationResponse)
async def optimize_grid(
    request: GridOptimizationRequest,
    model_loader: ModelLoader = Depends(get_model_loader)
):
    """Optimize grid operations using AI"""
    try:
        grid_model = model_loader.get_model('grid_balancing')
        results = []
        recommendations = []
        total_savings = 0.0
        
        for i, (renewable, load) in enumerate(zip(request.renewable_generation, request.load_demand)):
            # Calculate curtailment risk
            oversupply = renewable - load
            curtailment_risk = max(0, min(1, oversupply / load)) if load > 0 else 0
            
            # Determine optimal dispatch
            if oversupply > 0:
                # Excess renewable - charge batteries or curtail
                battery_charge = min(oversupply, request.battery_capacity * 0.2)  # 20% of capacity per hour
                curtailment = max(0, oversupply - battery_charge)
                grid_export = curtailment * 0.8  # 80% of curtailed energy can be exported
                cost_saving = grid_export * 45.0  # Assume $45/MWh export price
            else:
                # Deficit - discharge batteries or import
                battery_discharge = min(abs(oversupply), request.battery_capacity * 0.2)
                grid_import = max(0, abs(oversupply) - battery_discharge)
                cost_saving = -grid_import * 60.0  # Assume $60/MWh import cost
            
            total_savings += cost_saving
            
            results.append({
                'hour': i,
                'battery_charge_mw': battery_charge if oversupply > 0 else 0,
                'battery_discharge_mw': battery_discharge if oversupply < 0 else 0,
                'grid_import_mw': grid_import if oversupply < 0 else 0,
                'grid_export_mw': grid_export if oversupply > 0 else 0,
                'curtailment_mw': curtailment if oversupply > 0 else 0
            })
        
        # Generate recommendations
        if total_savings > 1000:
            recommendations.append(f"Potential cost savings: ${total_savings:,.2f}")
        if max(request.renewable_generation) > request.grid_capacity * 0.8:
            recommendations.append("High renewable generation - consider energy storage")
        
        curtailment_risk_list = [
        float(result['curtailment_mw'] / max(1.0, renewable)) 
        for result, renewable in zip(results, request.renewable_generation)
    ]
        return GridOptimizationResponse(
            optimal_dispatch=results,
            curtailment_risk=curtailment_risk_list,
            recommendations=recommendations,
            cost_savings=total_savings
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Grid optimization failed: {str(e)}")

@router.post("/detect/theft", response_model=TheftDetectionResponse)
async def detect_theft(
    request: TheftDetectionRequest,
    model_loader: ModelLoader = Depends(get_model_loader)
):
    """Detect electricity theft using AI model"""
    try:
        theft_model = model_loader.get_model('theft_detection')
        alerts = []
        high_risk_count = 0
        
        for customer in request.customer_data:
            if theft_model is not None:
                try:
                    # Prepare features for theft detection
                    features = _prepare_theft_features(customer)
                    feature_df = pd.DataFrame([features])
                    
                    if hasattr(theft_model, 'predict_proba'):
                        theft_prob = theft_model.predict_proba(feature_df)[0][1]
                    else:
                        theft_prob = theft_model.predict(feature_df)[0]
                    
                    risk_level = "HIGH" if theft_prob > 0.7 else "MEDIUM" if theft_prob > 0.4 else "LOW"
                    
                except Exception as e:
                    theft_prob = _rule_based_theft_detection(customer)
                    risk_level = "HIGH" if theft_prob > 0.7 else "MEDIUM" if theft_prob > 0.4 else "LOW"
            else:
                theft_prob = _rule_based_theft_detection(customer)
                risk_level = "HIGH" if theft_prob > 0.7 else "MEDIUM" if theft_prob > 0.4 else "LOW"
            
            if risk_level == "HIGH":
                high_risk_count += 1
                action = "Immediate investigation required"
            elif risk_level == "MEDIUM":
                action = "Schedule inspection"
            else:
                action = "Normal monitoring"
            
            alerts.append({
                'customer_id': customer.get('id', 'unknown'),
                'theft_probability': float(theft_prob),
                'risk_level': risk_level,
                'recommended_action': action,
                'model_used': theft_model is not None
            })
        
        return TheftDetectionResponse(
            alerts=alerts,
            high_risk_customers=high_risk_count,
            model_used=theft_model is not None
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Theft detection failed: {str(e)}")

@router.get("/models/status")
async def get_model_status(model_loader: ModelLoader = Depends(get_model_loader)):
    """Get status of all loaded models"""
    return model_loader.list_loaded_models()

# Helper functions
def _fallback_load_prediction(features: Dict) -> float:
    """Fallback load prediction when model is unavailable"""
    base_load = 1200
    hour_effect = 300 * np.sin((features['hour'] - 6) * np.pi / 12)
    weekend_effect = -200 if features['is_weekend'] else 0
    seasonal_effect = 100 * np.sin((features['month'] - 1) * np.pi / 6)
    
    return base_load + hour_effect + weekend_effect + seasonal_effect + np.random.normal(0, 50)

def _prepare_theft_features(customer: Dict) -> Dict:
    """Prepare features for theft detection"""
    return {
        'consumption_change_rate': customer.get('consumption_change', 0),
        'voltage_deviation_pct': customer.get('voltage_anomalies', 0) * 100,
        'load_factor': customer.get('load_factor', 0.7),
        'neighbor_correlation': customer.get('neighbor_correlation', 0.5),
        'usage_pattern_change': customer.get('usage_pattern_change', 0.2)
    }

def _rule_based_theft_detection(customer: Dict) -> float:
    """Rule-based theft detection fallback"""
    consumption_change = abs(customer.get('consumption_change', 0))
    voltage_anomalies = customer.get('voltage_anomalies', 0)
    neighbor_diff = abs(customer.get('neighbor_difference', 0))
    
    return min(1.0, consumption_change * 0.6 + voltage_anomalies * 0.3 + neighbor_diff * 0.1)

def _fallback_load_shedding(grid_conditions: Dict[str, Any]) -> Dict[str, Any]:
    """Fallback load shedding prediction when model is unavailable"""
    frequency = grid_conditions.get('grid_frequency', 60.0)
    voltage = grid_conditions.get('voltage_level', 1.0)
    reserve = grid_conditions.get('reserve_margin', 0.1)
    deficit = grid_conditions.get('load_demand', 0) - grid_conditions.get('generation_capacity', 0)
    
    # Simple rule-based fallback (same as your Python code)
    probability = 0.0
    
    # Frequency impact (very important)
    if frequency < 59.8:
        probability += 0.3
    elif frequency < 59.9:
        probability += 0.15
    
    # Voltage impact
    if voltage < 0.95:
        probability += 0.2
    elif voltage < 0.98:
        probability += 0.1
    
    # Reserve margin impact
    if reserve < 0.05:
        probability += 0.4
    elif reserve < 0.1:
        probability += 0.2
    elif reserve < 0.15:
        probability += 0.1
    
    # Load-generation balance
    if deficit > 0:
        probability += min(0.3, deficit / grid_conditions.get('generation_capacity', 1))
    
    # Peak hour impact
    if grid_conditions.get('is_peak_hour', False):
        probability += 0.1
    
    # Cap probability at 0.95
    probability = min(0.95, probability)
    
    shedding_required = probability > 0.6
    
    return {
        'shedding_probability': float(probability),
        'shedding_required': shedding_required,
        'model_used': False,
        'recommended_action': 'Initiate load shedding immediately' if shedding_required else 'Monitor grid conditions',
        'confidence': max(0.7, 1.0 - probability)  # Higher confidence for extreme probabilities
    }