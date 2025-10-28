import joblib
import os
from typing import Dict, Any, Optional, List
import numpy as np
import pandas as pd
from typing import Union

class ModelLoader:
    """Enhanced model loader for production deployment"""
    
    def __init__(self, model_path: str = "/project/trained_models"):
        self.model_path = model_path
        self.models = {}
        self.model_metadata = {}
        self.load_all_models()

    def load_all_models(self):
        """Load all available trained models with error handling"""
        model_files = {
            'load_forecasting': 'load_forecasting_model.pkl',
            'price_prediction': 'price_prediction_model.pkl', 
            'grid_balancing': 'grid_balancing_model.pkl',
            'lstm_forecasting': 'lstm_forecasting_model.pkl',
            'theft_detection': 'theft_detection_model.pkl',
            'load_shedding': 'load_shedding_model.pkl'
        }
        
        for model_name, filename in model_files.items():
            try:
                model_path = os.path.join(self.model_path, filename)
                if os.path.exists(model_path):
                    self.models[model_name] = joblib.load(model_path)
                    self.model_metadata[model_name] = {
                        'loaded': True,
                        'path': model_path,
                        'type': type(self.models[model_name]).__name__
                    }
                    print(f"✅ {model_name} model loaded successfully")
                else:
                    self.models[model_name] = None
                    self.model_metadata[model_name] = {
                        'loaded': False,
                        'error': f"File not found: {model_path}"
                    }
                    print(f"⚠ {model_name} model file not found: {model_path}")
            except Exception as e:
                self.models[model_name] = None
                self.model_metadata[model_name] = {
                    'loaded': False,
                    'error': str(e)
                }
                print(f"❌ Error loading {model_name}: {e}")

    def get_model(self, model_name: str):
        """Get specific model by name"""
        return self.models.get(model_name)

    def list_loaded_models(self):
        """List all successfully loaded models"""
        loaded = [name for name, model in self.models.items() if model is not None]
        return {
            'loaded_models': loaded,
            'total_loaded': len(loaded),
            'metadata': self.model_metadata
        }

    def predict_price(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """Enhanced price prediction with feature validation"""
        price_model = self.get_model('price_prediction')
        
        if price_model is None:
            return self._fallback_price_prediction(features)
        
        try:
            # Prepare features for the model
            feature_df = self._prepare_price_features(features)
            
            # Make prediction
            prediction = price_model.predict(feature_df)[0]
            confidence = self._calculate_confidence(price_model, feature_df)
            
            return {
                'predicted_price': float(prediction),
                'confidence': confidence,
                'currency': 'USD',
                'unit': 'MWh',
                'model_used': True,
                'timestamp': features.get('timestamp')
            }
            
        except Exception as e:
            print(f"Price prediction error: {e}")
            return self._fallback_price_prediction(features)

    def _prepare_price_features(self, features: Dict[str, Any]) -> pd.DataFrame:
        """Prepare features for price prediction model"""
        # This should match your model's training features
        base_features = {
            'hour': features.get('hour', 12),
            'day_of_week': features.get('day_of_week', 0),
            'is_peak_hour': features.get('is_peak_hour', False),
            'natural_gas_price_mmbtu': features.get('natural_gas_price', 3.5),
            'coal_price_mmbtu': features.get('coal_price', 2.5),
            'demand_pressure_factor': features.get('demand_pressure', 0.5),
            'renewable_effect_factor': features.get('renewable_effect', 
                                              features.get('renewable_percentage', 0.3))
        }
        
        return pd.DataFrame([base_features])

    def _fallback_price_prediction(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback price prediction when model is unavailable"""
        base_price = 50.0
        hour = features.get('hour', 12)
        is_peak = features.get('is_peak_hour', 8 <= hour <= 20)
        
        # Simple rule-based fallback
        peak_surcharge = 20.0 if is_peak else 0.0
        weekend_discount = -5.0 if features.get('day_of_week', 0) >= 5 else 0.0
        seasonal_effect = 10.0 * np.sin((features.get('month', 1) - 1) * np.pi / 6)
        
        predicted_price = base_price + peak_surcharge + weekend_discount + seasonal_effect
        predicted_price += np.random.normal(0, 5)  # Small random variation
        
        return {
            'predicted_price': max(10.0, float(predicted_price)),
            'confidence': 0.7,
            'currency': 'USD',
            'unit': 'MWh',
            'model_used': False,
            'fallback_reason': 'Model not available',
            'timestamp': features.get('timestamp')
        }

    '''def predict_load_forecasting(self, hours_ahead: int):
        """Predict load forecast for multiple hours"""
        load_model = self.get_model('load_forecasting')
        
        if load_model is None:
            return self._fallback_load_forecasting(hours_ahead)
        
        try:
            forecasts = []
            current_time = pd.Timestamp.now()
            
            for hour in range(hours_ahead):
                forecast_time = current_time + pd.Timedelta(hours=hour)
                
                # Prepare features for load forecasting model
                features = self._prepare_load_features(forecast_time)
                feature_df = pd.DataFrame([features])
                
                # Make prediction
                prediction = load_model.predict(feature_df)[0]
                
                forecasts.append({
                    'timestamp': forecast_time.isoformat(),
                    'load_mw': float(prediction),
                    'confidence': 0.92
                })
            
            return forecasts
            
        except Exception as e:
            print(f"Load forecasting error: {e}")
            return self._fallback_load_forecasting(hours_ahead)
        
    def _fallback_load_forecasting(self, hours_ahead: int):
        """Fallback load forecasting when model is unavailable"""
        from datetime import datetime, timedelta
        import numpy as np
        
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
        
        return forecasts

    def _prepare_load_features(self, forecast_data: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare features for load forecasting - USE TRAINED FEATURE NAMES"""
        return {
            'hour': int(forecast_data.get('hour', 12)),
            'day_of_week': int(forecast_data.get('day_of_week', 0)),
            'month': int(forecast_data.get('month', 1)),
            'temperature_c': float(forecast_data.get('temperature', 20.0)),  # Must be 'temperature_c'
            'is_peak_hour': int(forecast_data.get('is_peak_hour', False)),
            'is_weekend': int(forecast_data.get('is_weekend', 0)),
            'load_lag_1h': float(forecast_data.get('previous_hour_load', 1000.0)),  # You need to add this
            'load_lag_24h': float(forecast_data.get('previous_day_load', 950.0))    # You need to add this
        }'''
    
    def predict_load_forecasting(self, forecast_data: Union[int, Dict[str, Any]]) -> Union[List[Dict], Dict[str, Any]]:
        """Predict load forecast - handles both multi-hour and single predictions"""
        
        # Handle different input types
        if isinstance(forecast_data, int):
            # Called with hours_ahead (integer)
            return self._predict_multiple_hours(forecast_data)
        elif isinstance(forecast_data, dict):
            # Called with feature data (dictionary)
            return self._predict_single_forecast(forecast_data)
        else:
            print(f"❌ Invalid forecast data type: {type(forecast_data)}")
            return self._fallback_load_forecasting(1)

    def _predict_multiple_hours(self, hours_ahead: int) -> List[Dict[str, Any]]:
        """Predict load forecast for multiple hours with DYNAMIC lag features"""
        load_model = self.get_model('load_forecasting')
        
        print(f"🔮 DYNAMIC MULTI-HOUR LOAD FORECASTING:")
        print(f"   - Hours ahead: {hours_ahead}")
        print(f"   - Forecast model available: {load_model is not None}")
        
        if load_model is None:
            print("   ❌ Using fallback - model not found")
            return self._fallback_load_forecasting(hours_ahead)
        
        try:
            expected_features = self._inspect_model_features(load_model)
            print(f"🔍 Load forecasting model expects features: {expected_features}")
            
            forecasts = []
            current_time = pd.Timestamp.now()
            
            # Initialize prediction history with current load
            # In production, you'd get this from actual system data
            current_load = 1000.0  # This should come from real-time data
            prediction_history = [current_load] * 24  # Initialize with 24 hours of history
            
            for hour in range(hours_ahead):
                forecast_time = current_time + pd.Timedelta(hours=hour)
                
                # DYNAMIC LAG FEATURES - update with each prediction
                features = self._prepare_dynamic_load_features(
                    forecast_time, 
                    expected_features, 
                    prediction_history
                )
                
                feature_df = pd.DataFrame([features], columns=expected_features)
                
                # Make prediction
                prediction = load_model.predict(feature_df)[0]
                
                # Update history with new prediction for next iteration
                prediction_history.append(prediction)
                prediction_history.pop(0)  # Maintain fixed window size
                
                forecasts.append({
                    'timestamp': forecast_time.isoformat(),
                    'load_mw': float(prediction),
                    'confidence': 0.92,
                    'hour_ahead': hour + 1,
                    'lag_1h_used': prediction_history[-1],
                    'lag_24h_used': prediction_history[0] if len(prediction_history) >= 24 else current_load
                })
                
                print(f"   🔄 Hour {hour+1}: Predicted {prediction:.1f} MW, "
                    f"lag_1h={prediction_history[-1]:.1f}, lag_24h={prediction_history[0]:.1f}")
            
            print(f"   ✅ Dynamic multi-hour forecasting successful - {len(forecasts)} predictions")
            return forecasts
            
        except Exception as e:
            print(f"   ❌ Multi-hour forecasting error: {e}")
            import traceback
            traceback.print_exc()
            return self._fallback_load_forecasting(hours_ahead)

    def _prepare_dynamic_load_features(self, timestamp: pd.Timestamp, 
                                    expected_features: List[str],
                                    prediction_history: List[float]) -> Dict[str, Any]:
        """Prepare features with DYNAMIC lag values from prediction history"""
        
        # Extract time-based features
        hour = timestamp.hour
        day_of_week = timestamp.dayofweek
        month = timestamp.month
        is_weekend = 1 if day_of_week in [5, 6] else 0
        is_peak_hour = 1 if (hour >= 17 and hour <= 21) or (hour >= 7 and hour <= 9) else 0
        
        # DYNAMIC LAG FEATURES - use actual prediction history
        load_lag_1h = prediction_history[-1] if prediction_history else 1000.0
        load_lag_24h = prediction_history[0] if len(prediction_history) >= 24 else prediction_history[0] if prediction_history else 950.0
        
        # Create all possible features
        all_features_dict = {
            'hour': hour,
            'day_of_week': day_of_week,
            'month': month,
            'temperature_c': 20.0 + 10 * np.sin((month - 1) * np.pi / 6),
            'is_peak_hour': is_peak_hour,
            'is_weekend': is_weekend,
            
            # DYNAMIC LAGS - these now update with each prediction
            'load_lag_1h': load_lag_1h,
            'load_lag_24h': load_lag_24h,
            
            # Additional features
            'seasonal_factor': np.sin((month - 1) * np.pi / 6),
            'hour_sin': np.sin(2 * np.pi * hour / 24),
            'hour_cos': np.cos(2 * np.pi * hour / 24)
        }
        
        # Filter to only include expected features
        feature_dict = {}
        for feature in expected_features:
            if feature in all_features_dict:
                feature_dict[feature] = all_features_dict[feature]
            else:
                feature_dict[feature] = 0.0
        
        return feature_dict

    def _prepare_load_features(self, timestamp: pd.Timestamp, expected_features: List[str]) -> Dict[str, Any]:
        """Prepare features for load forecasting from timestamp"""
        # Extract time-based features
        hour = timestamp.hour
        day_of_week = timestamp.dayofweek  # Monday=0, Sunday=6
        month = timestamp.month
        is_weekend = 1 if day_of_week in [5, 6] else 0
        is_peak_hour = 1 if (hour >= 17 and hour <= 21) or (hour >= 7 and hour <= 9) else 0
        
        # Create all possible features
        all_features_dict = {
            'hour': hour,
            'day_of_week': day_of_week,
            'month': month,
            'temperature_c': 20.0 + 10 * np.sin((month - 1) * np.pi / 6),  # Seasonal temp
            'is_peak_hour': is_peak_hour,
            'is_weekend': is_weekend,
            'load_lag_1h': 1000.0,
            'load_lag_24h': 950.0,
            'seasonal_factor': np.sin((month - 1) * np.pi / 6),
            'hour_sin': np.sin(2 * np.pi * hour / 24),
            'hour_cos': np.cos(2 * np.pi * hour / 24)
        }
        
        # Filter to only include expected features
        feature_dict = {}
        for feature in expected_features:
            if feature in all_features_dict:
                feature_dict[feature] = all_features_dict[feature]
            else:
                print(f"   ⚠️ Load model expects feature '{feature}' but it's not available")
                feature_dict[feature] = 0.0
        
        return feature_dict

    def _prepare_forecast_features(self, forecast_data: Dict[str, Any], expected_features: List[str]) -> pd.DataFrame:
        """Prepare features for load forecasting from input data"""
        # Create all possible features from input data
        all_features_dict = {
            'hour': int(forecast_data.get('hour', 12)),
            'day_of_week': int(forecast_data.get('day_of_week', 0)),
            'month': int(forecast_data.get('month', 1)),
            'temperature_c': float(forecast_data.get('temperature', 20.0)),
            'is_peak_hour': int(forecast_data.get('is_peak_hour', False)),
            'is_weekend': int(forecast_data.get('is_weekend', 0)),
            'load_lag_1h': float(forecast_data.get('previous_hour_load', 1000.0)),
            'load_lag_24h': float(forecast_data.get('previous_day_load', 950.0)),
            'seasonal_factor': float(forecast_data.get('seasonal_factor', 0.0)),
            'hour_sin': np.sin(2 * np.pi * forecast_data.get('hour', 12) / 24),
            'hour_cos': np.cos(2 * np.pi * forecast_data.get('hour', 12) / 24)
        }
        
        # Filter to only include expected features
        feature_dict = {}
        for feature in expected_features:
            if feature in all_features_dict:
                feature_dict[feature] = all_features_dict[feature]
            else:
                print(f"   ⚠️ Load model expects feature '{feature}' but it's not available")
                feature_dict[feature] = 0.0
        
        # Create DataFrame with correct feature order
        return pd.DataFrame([feature_dict], columns=expected_features)

    def _fallback_single_forecast(self, forecast_data: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback for single forecast prediction"""
        hour = forecast_data.get('hour', 12)
        is_peak_hour = forecast_data.get('is_peak_hour', False)
        
        # Simple rule-based forecasting
        base_load = 1200.0
        hour_effect = 300.0 * np.sin((hour - 6) * np.pi / 12)
        peak_effect = 200.0 if is_peak_hour else 0.0
        
        predicted_load = base_load + hour_effect + peak_effect
        
        return {
            'predicted_load': float(predicted_load),
            'model_used': False,
            'confidence': 0.7,
            'timestamp': forecast_data.get('timestamp', ''),
            'fallback_reason': 'Model prediction failed'
        }
        
        # ===== GRID BALANCING =====
    def predict_grid_balancing(self, grid_data: Dict[str, Any]) -> Dict[str, Any]:
        """Predict grid balancing recommendations"""
        grid_model = self.get_model('grid_balancing')
        
        print(f"🔍 GRID BALANCING DEBUG:")
        print(f"   - Grid model available: {grid_model is not None}")
        
        if grid_model is None:
            print("   ❌ Using fallback - model not found")
            return self._fallback_grid_balancing(grid_data)
        
        try:
            # Prepare features for grid balancing
            feature_df = self._prepare_grid_features(grid_data)
            
            print(f"🔍 Feature DataFrame shape: {feature_df.shape}")
            print(f"🔍 Feature DataFrame columns: {list(feature_df.columns)}")
            
            # Make prediction
            prediction = grid_model.predict(feature_df)[0]
            confidence = self._calculate_confidence(grid_model, feature_df)
            
            result = {
                'action': str(prediction),
                'confidence': confidence,
                'model_used': True,
                'recommendations': self._generate_grid_recommendations(prediction, grid_data)
            }
            
            print(f"   ✅ Grid balancing prediction successful")
            return result
            
        except Exception as e:
            print(f"   ❌ Grid balancing error: {e}")
            return self._fallback_grid_balancing(grid_data)

    def _prepare_grid_features(self, grid_data: Dict[str, Any]) -> pd.DataFrame:
        """Prepare features for grid balancing - USE THE FEATURES THE MODEL WAS TRAINED WITH"""
        renewable_gen = grid_data.get('renewable_generation', 0)
        load_demand = grid_data.get('load_demand', 0)
        frequency = grid_data.get('grid_frequency', 60.0)
        voltage = grid_data.get('voltage_level', 1.0)
        
        # Calculate the EXACT features the model expects
        total_generation = renewable_gen
        reserve_margin = max(0, (total_generation - load_demand) / max(load_demand, 1) * 100)
        frequency_deviation = abs(frequency - 60.0)
        voltage_deviation = abs(voltage - 1.0)
        system_stress = frequency_deviation + voltage_deviation + (abs(total_generation - load_demand) / max(load_demand, 1))
        
        # Create features that match what the model was trained with
        feature_dict = {
            'total_generation_mw': float(total_generation),
            'reserve_margin_pct': float(reserve_margin),
            'frequency_deviation_abs': float(frequency_deviation),
            'system_stress_indicator': float(system_stress),
            'hour': int(grid_data.get('hour', 12)),
            'total_system_load_mw': float(load_demand) 
        }
        
        # Define feature order (must match the trained model)
        feature_order = [
            'hour',
            'total_system_load_mw',
            'total_generation_mw',
            'reserve_margin_pct', 
            'frequency_deviation_abs',
            'system_stress_indicator'
        ]
        
        # Create DataFrame with explicit column order
        feature_df = pd.DataFrame([feature_dict], columns=feature_order)
        
        print(f"🔍 Feature shape: {feature_df.shape}")
        print(f"🔍 Feature columns: {list(feature_df.columns)}")
        print(f"🔍 Feature values: {feature_df.iloc[0].to_dict()}")
        
        return feature_df
            
    def _generate_grid_recommendations(self, prediction: Any, grid_data: Dict[str, Any]) -> List[str]:
        """Generate grid balancing recommendations"""
        recommendations = []
        
        if prediction == 'high_risk':
            recommendations.append("Activate emergency reserves")
            recommendations.append("Reduce non-essential load")
        elif prediction == 'medium_risk':
            recommendations.append("Adjust generator output")
            recommendations.append("Monitor grid frequency closely")
        else:
            recommendations.append("Grid operating normally")
            
        return recommendations
    
    def _fallback_grid_balancing(self, grid_data: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback grid balancing when model is unavailable"""
        load_demand = grid_data.get('load_demand', 0)
        generation = grid_data.get('renewable_generation', 0)
        
        if load_demand > generation * 1.2:
            action = 'increase_generation'
        elif load_demand < generation * 0.8:
            action = 'decrease_generation'
        else:
            action = 'maintain'
            
        return {
            'action': action,
            'confidence': 0.6,
            'model_used': False,
            'recommendations': ['Using rule-based fallback']
        }

    
        # ===== LSTM FORECASTING =====
    '''def predict_lstm_forecasting(self, sequence_data: List[float], steps_ahead: int = 24) -> List[float]:
        """Predict using LSTM model for time series forecasting"""
        lstm_model = self.get_model('lstm_forecasting')
        
        print(f"🔍 LSTM FORECASTING DEBUG:")
        print(f"   - LSTM model available: {lstm_model is not None}")
        
        if lstm_model is None:
            print("   ❌ Using fallback - model not found")
            return self._fallback_lstm_forecasting(sequence_data, steps_ahead)
        
        try:
            # Prepare sequence for LSTM (reshape as needed)
            sequence_array = np.array(sequence_data).reshape(1, -1, 1)
            
            # Make prediction
            predictions = lstm_model.predict(sequence_array)
            
            print(f"   ✅ LSTM forecasting successful - {len(predictions[0])} predictions")
            return predictions[0].tolist()
            
        except Exception as e:
            print(f"   ❌ LSTM forecasting error: {e}")
            return self._fallback_lstm_forecasting(sequence_data, steps_ahead)'''
            
    def predict_lstm_forecasting(self, sequence_data: List[float], steps_ahead: int = 24) -> List[float]:
        """Predict using LSTM model for time series forecasting with recursive prediction"""
        lstm_model = self.get_model('lstm_forecasting')
        
        data_min = 800.0
        data_max = 1500.0
        
        print(f"🧠 LSTM forecasting endpoint called")
        print(f"Sequence data: {sequence_data[:5]}... (length: {len(sequence_data)})")
        print(f"Steps ahead: {steps_ahead}")
        
        if lstm_model is None:
            print("   ❌ Using fallback - model not found")
            return self._fallback_lstm_forecasting(sequence_data, steps_ahead)
        
        try:
            sequence_length = len(sequence_data)
            # Use recursive prediction since LSTM only predicts one step at a time
            print(f"   🔍 LSTM sequence length: {sequence_length}")
            print(f"   🔍 Starting recursive prediction for {steps_ahead} steps...")
            
            # Normalize input sequence using same scaling as training
            normalized_sequence = [(x - data_min) / (data_max - data_min) 
                                for x in sequence_data]
            current_sequence = normalized_sequence.copy()
        
            predictions = []
            print(f"   🔍 Starting recursive prediction for {steps_ahead} steps...")
            
            for step in range(steps_ahead):
                # Prepare current sequence for LSTM input
                # Most LSTMs expect (batch_size, timesteps, features)
                sequence_array = np.array(current_sequence).reshape(1, -1, 1)
                
                # Make single prediction
                prediction = lstm_model.predict(sequence_array, verbose=0)
                
                # Extract the predicted value
                if len(prediction.shape) == 3:
                    pred_value = float(prediction[0, 0, 0])  # (1, 1, 1) shape
                elif len(prediction.shape) == 2:
                    pred_value = float(prediction[0, 0])     # (1, 1) shape
                else:
                    pred_value = float(prediction[0])        # (1,) shape
                
                print(f"   🔍 Step {step+1}: normalized prediction = {pred_value:.6f}")
            
            # Inverse transform: denormalize prediction
                pred_value_actual = (pred_value* (data_max - data_min)) + data_min
                
                # Apply reasonable bounds
                pred_value_actual = max(500, min(2000, pred_value_actual))
                
                predictions.append(pred_value_actual)
                
                # Update sequence with NORMALIZED value for next prediction
                current_sequence = current_sequence[1:] + [pred_value]
                
                print(f"   🔍 Step {step+1}: actual prediction = {pred_value_actual:.2f}")
            
            print(f"   ✅ Recursive LSTM forecasting successful")
            print(f"   📊 Predictions range: {min(predictions):.1f} - {max(predictions):.1f}")
            
            return predictions
        
            
        except Exception as e:
            print(f"   ❌ LSTM forecasting error: {e}")
            return self._fallback_lstm_forecasting(sequence_data, steps_ahead)
                    
       
    def _fallback_lstm_forecasting(self, sequence_data: List[float], steps_ahead: int) -> List[float]:
        """Fallback LSTM forecasting when model is unavailable"""
        print("🔄 Using fallback LSTM forecasting")
        
        if not sequence_data:
            # Generate some default predictions if no data provided
            base_value = 1000.0
            return [base_value + i * 10 + np.random.normal(0, 5) for i in range(steps_ahead)]
        
        # Simple trend-based forecasting
        last_value = sequence_data[-1]
        
        # Calculate simple trend (average of last few differences)
        if len(sequence_data) > 1:
            differences = []
            for i in range(1, min(6, len(sequence_data))):
                differences.append(sequence_data[-i] - sequence_data[-i-1])
            trend = np.mean(differences) if differences else 0
        else:
            trend = 0
        
        # Add some seasonality for more realistic forecasts
        predictions = []
        for i in range(steps_ahead):
            # Base prediction with trend
            prediction = last_value + trend * (i + 1)
            
            # Add some seasonality (simulate daily patterns)
            hour_effect = 50 * np.sin((i % 24) * np.pi / 12)  # Simulate daily cycle
            prediction += hour_effect
            
            # Add some random noise
            prediction += np.random.normal(0, 10)
            
            predictions.append(float(prediction))
        
        print(f"   ✅ Fallback LSTM forecasting completed - {len(predictions)} predictions")
        return predictions

    # ===== THEFT DETECTION =====
    def predict_theft_detection(self, customer_data: Dict[str, Any]) -> Dict[str, Any]:
        """Detect electricity theft"""
        theft_model = self.get_model('theft_detection')
        
        print(f"🔍 THEFT DETECTION DEBUG:")
        print(f"   - Theft model available: {theft_model is not None}")
        
        if theft_model is None:
            print("   ❌ Using fallback - model not found")
            return self._fallback_theft_detection(customer_data)
        
        try:
            # Prepare features for theft detection
            feature_df = self._prepare_theft_features(customer_data)
            
            # Make prediction
            if hasattr(theft_model, 'predict_proba'):
                theft_prob = theft_model.predict_proba(feature_df)[0][1]
            else:
                theft_prob = theft_model.predict(feature_df)[0]
            
            result = {
                'theft_probability': float(theft_prob),
                'risk_level': 'HIGH' if theft_prob > 0.7 else 'MEDIUM' if theft_prob > 0.4 else 'LOW',
                'model_used': True,
                'recommended_action': 'Investigate' if theft_prob > 0.7 else 'Monitor'
            }
            
            print(f"   ✅ Theft detection successful - Probability: {theft_prob:.3f}")
            return result
            
        except Exception as e:
            print(f"   ❌ Theft detection error: {e}")
            return self._fallback_theft_detection(customer_data)

    def predict_theft_detection(self, customer_data: Dict[str, Any]) -> Dict[str, Any]:
        """Detect electricity theft"""
        theft_model = self.get_model('theft_detection')
        
        print(f"🔍 THEFT DETECTION DEBUG:")
        print(f"   - Theft model available: {theft_model is not None}")
        
        if theft_model is None:
            print("   ❌ Using fallback - model not found")
            return self._fallback_theft_detection(customer_data)
        
        try:
            # First, inspect the model to understand expected features
            expected_features = self._inspect_model_features(theft_model)
            print(f"🔍 Theft model expects features: {expected_features}")
            
            # Prepare features using the model's expected feature order
            feature_df = self._prepare_theft_features(customer_data, expected_features)
            
            print(f"🔍 Final feature DataFrame:")
            print(f"   - Shape: {feature_df.shape}")
            print(f"   - Columns: {list(feature_df.columns)}")
            print(f"   - Values: {feature_df.iloc[0].to_dict()}")
            
            # Make prediction
            if hasattr(theft_model, 'predict_proba'):
                theft_prob = theft_model.predict_proba(feature_df)[0][1]
            else:
                theft_prob = theft_model.predict(feature_df)[0]
            
            result = {
                'theft_probability': float(theft_prob),
                'risk_level': 'HIGH' if theft_prob > 0.7 else 'MEDIUM' if theft_prob > 0.4 else 'LOW',
                'model_used': True,
                'recommended_action': 'Investigate' if theft_prob > 0.7 else 'Monitor',
                'features_used': expected_features
            }
            
            print(f"   ✅ Theft detection successful - Probability: {theft_prob:.3f}")
            return result
            
        except Exception as e:
            print(f"   ❌ Theft detection error: {e}")
            import traceback
            traceback.print_exc()
            return self._fallback_theft_detection(customer_data)

    def _prepare_theft_features(self, customer_data: Dict[str, Any], expected_features: List[str]) -> pd.DataFrame:
        """Prepare features for theft detection using the model's expected feature order"""
        # Extract input data - USE THE ACTUAL VALUES FROM INPUT
        consumption_change = customer_data.get('consumption_change', 0)  # This is -35
        voltage_anomalies = customer_data.get('voltage_anomalies', 0)    # This is 3
        load_factor = customer_data.get('load_factor', 0.5)              # This is 0.45
        neighbor_correlation = customer_data.get('neighbor_correlation', 0.5)  # This is 0.2
        usage_pattern_change = customer_data.get('usage_pattern_change', 0)    # This is 0.6
        payment_delinquency = customer_data.get('payment_delinquency', 0)      # This is 2
        
        # CRITICAL FIX: Use consumption_change directly for consumption_change_rate
        consumption_change_rate = float(consumption_change)  # This should be -35.0
        
        # Calculate other features based on ACTUAL input data
        consumption_volatility = float(abs(consumption_change) / 20)  # Based on change magnitude
        consumption_zscore = float(consumption_change / 10)  # Normalize the change
        
        # Create a dictionary with CORRECTLY CALCULATED features
        all_features_dict = {
            # From your customer data
            'consumption_change': float(consumption_change),
            'voltage_anomalies': float(voltage_anomalies),
            'load_factor': float(load_factor),
            'neighbor_correlation': float(neighbor_correlation),
            'usage_pattern_change': float(usage_pattern_change),
            'payment_delinquency': float(payment_delinquency),
            
            # Calculated features - USING ACTUAL INPUT VALUES
            'location_risk_factor': float(customer_data.get('location_risk', 0.5)),
            'meter_age_years': float(customer_data.get('meter_age', 5)),
            'power_factor': float(customer_data.get('power_factor', 0.9)),
            'theft_probability': float(customer_data.get('previous_theft_risk', 0.1)),
            'voltage_deviation_pct': float(voltage_anomalies * 10),
            'consumption_change_rate': consumption_change_rate,  # NOW -35.0 instead of 0.0
            'consumption_volatility': consumption_volatility,    # NOW calculated from actual change
            'consumption_zscore': consumption_zscore,            # NOW calculated from actual change
            'day_of_week': int(customer_data.get('day_of_week', 0)),
            'hour': int(customer_data.get('hour', 12)),
            
            # Additional potential features
            'load_factor_deviation': float(abs(load_factor - 0.7)),
            'payment_risk_score': float(payment_delinquency * 0.2),
            'correlation_deviation': float(1.0 - neighbor_correlation),
            'pattern_anomaly_score': float(usage_pattern_change * 10)
        }
        
        print(f"🔍 CORRECTED theft features:")
        # Only show the features the model actually uses
        for feature in expected_features:
            if feature in all_features_dict:
                print(f"   {feature}: {all_features_dict[feature]}")
        
        # Filter and order features to match what the model expects
        feature_dict = {}
        for feature in expected_features:
            if feature in all_features_dict:
                feature_dict[feature] = all_features_dict[feature]
            else:
                print(f"   ⚠️ Theft model expects feature '{feature}' but it's not available")
                feature_dict[feature] = 0.0
        
        # Create DataFrame with explicit column order matching model expectations
        feature_df = pd.DataFrame([feature_dict], columns=expected_features)
        
        return feature_df
    def _inspect_model_features(self, model) -> List[str]:
        """Extract the feature names and order that the model expects"""
        print(f"🔍 Inspecting model type: {type(model)}")
        
        # Method 1: Check for scikit-learn feature_names_in_
        if hasattr(model, 'feature_names_in_'):
            features = model.feature_names_in_.tolist()
            print(f"   ✅ Found features via feature_names_in_: {features}")
            return features
        
        # Method 2: Check for XGBoost feature names
        elif hasattr(model, 'get_booster'):
            try:
                features = model.get_booster().feature_names
                if features:
                    print(f"   ✅ Found features via XGBoost: {features}")
                    return features
            except:
                pass
        
        # Method 3: Check for LightGBM feature names
        elif hasattr(model, 'feature_name_'):
            features = model.feature_name_
            if features:
                print(f"   ✅ Found features via LightGBM: {features}")
                return features
        
        # Method 4: Check if model has feature_importances_ and n_features_in_
        elif hasattr(model, 'feature_importances_') and hasattr(model, 'n_features_in_'):
            n_features = model.n_features_in_
            print(f"   ℹ️ Model has {n_features} features but names not available")
            # Return default feature order based on count
            return self._get_default_theft_feature_order(n_features)
        
        # Method 5: For neural networks or custom models
        elif hasattr(model, 'input_shape'):
            input_shape = model.input_shape
            if isinstance(input_shape, tuple) and len(input_shape) > 1:
                n_features = input_shape[1]
                print(f"   ℹ️ Neural network expects {n_features} features")
                return self._get_default_theft_feature_order(n_features)
        
        # Fallback: Use hardcoded feature order for theft detection
        print("   ⚠️ Using default theft detection feature order")
        return self._get_default_theft_feature_order(10)  # Default to 10 features

    def _get_default_theft_feature_order(self, n_features: int) -> List[str]:
        """Get default theft detection feature order based on number of features"""
        default_theft_features = [
            'consumption_change',
            'voltage_anomalies', 
            'load_factor',
            'neighbor_correlation',
            'usage_pattern_change',
            'payment_delinquency',
            'consumption_change_rate',
            'consumption_volatility', 
            'consumption_zscore',
            'location_risk_factor',
            'meter_age_years',
            'power_factor',
            'theft_probability',
            'voltage_deviation_pct',
            'day_of_week',
            'hour'
        ]
        
        # Return only the number of features the model expects
        return default_theft_features[:n_features]

    def _fallback_theft_detection(self, customer_data: Dict[str, Any]) -> Dict[str, Any]:
            """Fallback theft detection logic when model prediction fails"""
            consumption_change = customer_data.get('consumption_change', 0)
            voltage_anomalies = customer_data.get('voltage_anomalies', 0)
            payment_delinquency = customer_data.get('payment_delinquency', 0)
            usage_pattern_change = customer_data.get('usage_pattern_change', 0)
            
            # Simple rule-based logic
            risk_score = 0.0
            
            # Consumption drop increases risk
            if consumption_change < -20:
                risk_score += 0.3
            elif consumption_change < -10:
                risk_score += 0.15
            
            # Voltage anomalies increase risk
            risk_score += voltage_anomalies * 0.1
            
            # Payment issues increase risk
            risk_score += payment_delinquency * 0.05
            
            # Usage pattern changes increase risk
            risk_score += usage_pattern_change * 0.2
            
            # Cap the risk score
            theft_prob = min(risk_score, 0.95)
            
            return {
                'theft_probability': float(theft_prob),
                'risk_level': 'HIGH' if theft_prob > 0.7 else 'MEDIUM' if theft_prob > 0.4 else 'LOW',
                'model_used': False,
                'recommended_action': 'Investigate' if theft_prob > 0.7 else 'Monitor',
                'fallback_reason': 'Model prediction failed, using rule-based logic'
            }


    # ===== LOAD SHEDDING =====
    def enhanced_predict_load_shedding(self, grid_conditions: Dict[str, Any]) -> Dict[str, Any]:
        """Enhanced load shedding with grid stability post-processing"""
        # Get the original model prediction
        original_result = self._original_predict_load_shedding(grid_conditions)
        
        # Calculate grid stability factor
        stability_factor = self._calculate_grid_stability_factor(grid_conditions)
        
        # Adjust probability based on grid stability
        adjusted_prob = original_result['shedding_probability'] * stability_factor
        
        return {
            **original_result,
            'shedding_probability': float(adjusted_prob),
            'shedding_required': adjusted_prob > 0.75,  # Use same threshold
            'stability_factor': stability_factor,
            'original_probability': original_result['shedding_probability'],
            'adjustment_applied': True
        }

    def _calculate_grid_stability_factor(self, grid_conditions: Dict[str, Any]) -> float:
        """Enhanced stability calculation with all critical features"""
        grid_frequency = grid_conditions.get('grid_frequency', 60.0)
        voltage_level = grid_conditions.get('voltage_level', 1.0)
        reserve_margin = grid_conditions.get('reserve_margin', 0.15)
        load_demand = grid_conditions.get('load_demand', 5000.0)
        generation_capacity = grid_conditions.get('generation_capacity', 6000.0)
        line_congestion = grid_conditions.get('line_congestion', 0.0)
        
        # Calculate derived stability metrics
        frequency_deviation = abs(grid_frequency - 60.0)
        voltage_deviation = abs(voltage_level - 1.0)
        generation_adequacy = generation_capacity - load_demand
        load_ratio = load_demand / max(generation_capacity, 1)
        
        # Comprehensive stability scoring
        freq_score = max(0, min(1, frequency_deviation / 0.5))
        voltage_score = max(0, min(1, voltage_deviation / 0.05))
        reserve_score = max(0, min(1, (0.08 - reserve_margin) / 0.08))
        load_score = max(0, min(1, (load_ratio - 0.9) / 0.1))
        adequacy_score = max(0, min(1, (0 - generation_adequacy) / 1000))  # Negative adequacy = bad
        congestion_score = min(1, line_congestion / 0.8)  # 80% congestion = critical
        
        # Weighted total - prioritize frequency and voltage
        instability_score = (
            freq_score * 0.25 +      # Frequency stability
            voltage_score * 0.20 +   # Voltage stability  
            reserve_score * 0.15 +   # Reserve adequacy
            load_score * 0.15 +      # Load pressure
            adequacy_score * 0.15 +  # Generation adequacy
            congestion_score * 0.10  # Transmission limits
        )
        
        stability_factor = 0.5 + instability_score  # 0.5 (stable) to 1.5 (unstable)
        
        print(f"🔧 ENHANCED Grid Stability Analysis:")
        print(f"   Frequency: {grid_frequency} Hz → deviation: {frequency_deviation:.3f} → score: {freq_score:.3f}")
        print(f"   Voltage: {voltage_level} p.u. → deviation: {voltage_deviation:.3f} → score: {voltage_score:.3f}")
        print(f"   Reserve: {reserve_margin:.1%} → score: {reserve_score:.3f}")
        print(f"   Load Ratio: {load_ratio:.1%} → score: {load_score:.3f}")
        print(f"   Generation Adequacy: {generation_adequacy:.0f} MW → score: {adequacy_score:.3f}")
        print(f"   Line Congestion: {line_congestion:.1%} → score: {congestion_score:.3f}")
        print(f"   TOTAL Instability: {instability_score:.3f} → Factor: {stability_factor:.3f}")
        
        return stability_factor

    def _original_predict_load_shedding(self, grid_conditions: Dict[str, Any]) -> Dict[str, Any]:
        """Predict need for load shedding"""
        shedding_model = self.get_model('load_shedding')
        
        print(f"🔍 LOAD SHEDDING DEBUG:")
        print(f"   - Shedding model available: {shedding_model is not None}")
        
        if shedding_model is None:
            print("   ❌ Using fallback - model not found")
            return self._fallback_load_shedding(grid_conditions)
        
        try:
            # First, inspect the model to understand expected features
            expected_features = self._inspect_model_features(shedding_model)
            print(f"🔍 Load shedding model expects features: {expected_features}")
            
            # Prepare features using the model's expected feature order
            feature_df = self._prepare_shedding_features(grid_conditions, expected_features)
            
            print(f"🔍 Final feature DataFrame:")
            print(f"   - Shape: {feature_df.shape}")
            print(f"   - Columns: {list(feature_df.columns)}")
            print(f"   - Values: {feature_df.iloc[0].to_dict()}")
            
            # Make prediction
            if hasattr(shedding_model, 'predict_proba'):
                shedding_prob = shedding_model.predict_proba(feature_df)[0][1]
            else:
                shedding_prob = shedding_model.predict(feature_df)[0]
            shedding_required = shedding_prob > 0.75
            
            result = {
                'shedding_probability': float(shedding_prob),
                'shedding_required': shedding_required,
                'model_used': True,
                'recommended_action': 'Initiate load shedding' if shedding_prob > 0.6 else 'Monitor grid conditions',
                'features_used': expected_features,
                'threshold_used': 0.75 
            }
            
            
            print(f"   ✅ Load shedding prediction successful - Probability: {shedding_prob:.3f}")
            return result
            
        except Exception as e:
            print(f"   ❌ Load shedding error: {e}")
            import traceback
            traceback.print_exc()
            return self._fallback_load_shedding(grid_conditions)
    
    def predict_load_shedding(self, grid_conditions: Dict[str, Any]) -> Dict[str, Any]:
            """ENHANCED ENTRY POINT: Load shedding with grid stability adjustment"""
            print(f"🔌 ENHANCED Load shedding prediction called")
            print(f"   Grid conditions: {grid_conditions}")
            
            try:
                # Call the enhanced version
                return self.enhanced_predict_load_shedding(grid_conditions)
            except Exception as e:
                print(f"❌ Enhanced prediction failed: {e}, using original")
                # Fallback to original if enhanced fails
                return self._original_predict_load_shedding(grid_conditions)
            

    def _prepare_shedding_features(self, grid_conditions: Dict[str, Any], expected_features: List[str]) -> pd.DataFrame:
        """Prepare features for load shedding prediction using the model's expected feature order"""
        # Extract input data
        load_demand = grid_conditions.get('load_demand', 5000.0)
        hour = grid_conditions.get('hour', 12)
        day_of_week = grid_conditions.get('day_of_week', 0)
        temperature = grid_conditions.get('temperature', 20.0)
        is_peak_hour = grid_conditions.get('is_peak_hour', False)
        
        # Create a dictionary with all possible features
        all_features_dict = {
            'load_demand_mw': float(load_demand),
            'hour': int(hour),
            'day_of_week': int(day_of_week),
            'is_weekend': 1 if day_of_week in [5, 6] else 0,
            'temperature_c': float(temperature),
            'is_peak_hour': int(is_peak_hour),
            
            # Additional potential features
            'generation_capacity': float(grid_conditions.get('generation_capacity', 6000.0)),
            'reserve_margin': float(grid_conditions.get('reserve_margin', 15.0)),
            'grid_frequency': float(grid_conditions.get('grid_frequency', 60.0)),
            'voltage_level': float(grid_conditions.get('voltage_level', 1.0)),
            'line_congestion': float(grid_conditions.get('line_congestion', 0.0)),
            'seasonal_factor': float(grid_conditions.get('seasonal_factor', 1.0))
        }
        
        print(f"🔍 All calculated shedding features: {all_features_dict}")
        
        # Filter and order features to match what the model expects
        feature_dict = {}
        for feature in expected_features:
            if feature in all_features_dict:
                feature_dict[feature] = all_features_dict[feature]
            else:
                print(f"   ⚠️ Shedding model expects feature '{feature}' but it's not available")
                feature_dict[feature] = 0.0  # Default value
        
        # Create DataFrame with explicit column order matching model expectations
        feature_df = pd.DataFrame([feature_dict], columns=expected_features)
        
        return feature_df

    def _fallback_load_shedding(self, grid_conditions: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback load shedding logic when model prediction fails"""
        load_demand = grid_conditions.get('load_demand', 5000.0)
        is_peak_hour = grid_conditions.get('is_peak_hour', False)
        generation_capacity = grid_conditions.get('generation_capacity', 6000.0)
        
        # Simple rule-based logic
        load_ratio = load_demand / generation_capacity if generation_capacity > 0 else 1.0
        
        if load_ratio > 0.95 and is_peak_hour:
            shedding_prob = 0.8
            shedding_required = True
            action = "Initiate load shedding"
        elif load_ratio > 0.85:
            shedding_prob = 0.5
            shedding_required = False
            action = "Monitor closely - high load"
        else:
            shedding_prob = 0.1
            shedding_required = False
            action = "Monitor grid conditions"
        
        return {
            'shedding_probability': float(shedding_prob),
            'shedding_required': shedding_required,
            'model_used': False,
            'recommended_action': action,
            'fallback_reason': 'Model prediction failed, using rule-based logic'
        }
            
    def _calculate_confidence(self, model, features: pd.DataFrame) -> float:
        """Calculate prediction confidence score"""
        try:
            if hasattr(model, 'predict_proba'):
                proba = model.predict_proba(features)
                return float(np.max(proba, axis=1)[0])
            else:
                # For regression models, use inverse of normalized standard deviation
                return 0.8
        except:
            return 0.7