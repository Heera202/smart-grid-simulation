from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime

class PricePredictionRequest(BaseModel):
    timestamp: Optional[datetime] = None
    hour: int = Field(..., ge=0, le=23, description="Hour of day (0-23)")
    day_of_week: int = Field(..., ge=0, le=6, description="Day of week (0-6)")
    month: int = Field(..., ge=1, le=12, description="Month (1-12)")
    temperature: float = Field(..., description="Temperature in Celsius")
    load_forecast_mw: float = Field(..., description="Load forecast in MW")
    natural_gas_price: Optional[float] = Field(3.5, description="Natural gas price per MMBtu")
    coal_price: Optional[float] = Field(2.5, description="Coal price per MMBtu")
    renewable_percentage: Optional[float] = Field(0.3, description="Renewable energy percentage")

class PricePredictionResponse(BaseModel):
    predicted_price: float
    confidence: float
    currency: str
    unit: str
    model_used: bool
    timestamp: Optional[datetime]
    features_used: Dict[str, Any]

class LoadForecastRequest(BaseModel):
    hours_ahead: int = Field(24, ge=1, le=168, description="Hours to forecast ahead")
    include_weather: bool = Field(True, description="Include weather effects")

class ForecastItem(BaseModel):
    timestamp: str  # ISO format timestamp
    load_mw: float
    confidence: Optional[float] = None

class LoadForecastResponse(BaseModel):
    forecasts: List[Dict[str, Any]]  # Change from List[ForecastItem]
    model_used: str
    total_load_mw: float
    peak_load: Dict[str, Any]  # Change from ForecastItem
    
class GridOptimizationRequest(BaseModel):
    renewable_generation: List[float]
    load_demand: List[float]
    grid_capacity: float
    battery_capacity: float

class GridOptimizationResponse(BaseModel):
    optimal_dispatch: List[Dict[str, float]]
    curtailment_risk: List[float]
    recommendations: List[str]
    cost_savings: float
    
# ===== LSTM FORECASTING =====
class LSTMForecastRequest(BaseModel):
    sequence_data: List[float] = Field(..., description="Historical time series data")
    steps_ahead: int = Field(24, ge=1, le=168, description="Number of steps to forecast ahead")

class LSTMForecastResponse(BaseModel):
    predictions: List[float]
    steps_ahead: int
    model_used: bool
    timestamp: str
    
# ===== GRID BALANCING =====
class GridBalancingRequest(BaseModel):
    renewable_generation: float = Field(..., description="Current renewable generation in MW")
    load_demand: float = Field(..., description="Current load demand in MW")
    grid_frequency: float = Field(60.0, description="Grid frequency in Hz")
    voltage_level: float = Field(1.0, description="Voltage level (per unit)")
    battery_soc: float = Field(0.5, ge=0, le=100, description="Battery state of charge")
    hour: int = Field(..., ge=0, le=23, description="Current hour")
    is_peak_hour: bool = Field(False, description="Whether current hour is peak hour")

class GridBalancingResponse(BaseModel):
    action: str
    confidence: float
    model_used: bool
    recommendations: List[str]
    
# ===== LOAD SHEDDING =====
class LoadSheddingRequest(BaseModel):
    grid_frequency: float = Field(..., description="Grid frequency in Hz")
    voltage_level: float = Field(..., description="Voltage level (per unit)")
    generation_capacity: float = Field(..., description="Available generation capacity in MW")
    load_demand: float = Field(..., description="Current load demand in MW")
    reserve_margin: float = Field(..., description="Reserve margin percentage")
    hour: int = Field(..., ge=0, le=23, description="Current hour")
    is_peak_hour: bool = Field(False, description="Whether current hour is peak hour")

class LoadSheddingResponse(BaseModel):
    shedding_probability: float
    shedding_required: bool
    model_used: bool
    recommended_action: str
    

# ===== THEFT DETECTION =====
class TheftDetectionRequest(BaseModel):
    customer_data: List[Dict[str, Any]]

class TheftDetectionResponse(BaseModel):
    alerts: List[Dict[str, Any]]
    high_risk_customers: int
    model_used: bool
    
# ===== SINGLE CUSTOMER THEFT DETECTION =====
class CustomerTheftDetectionRequest(BaseModel):
    consumption_change: float = Field(0.0, description="Percentage change in consumption")
    voltage_anomalies: float = Field(0.0, description="Number of voltage anomalies")
    load_factor: float = Field(0.7, ge=0, le=1, description="Load factor")
    neighbor_correlation: float = Field(0.5, ge=0, le=1, description="Correlation with neighbors")
    usage_pattern_change: float = Field(0.2, description="Change in usage pattern")
    payment_delinquency: int = Field(0, description="Number of late payments")

class CustomerTheftDetectionResponse(BaseModel):
    theft_probability: float
    risk_level: str  # HIGH, MEDIUM, LOW
    model_used: bool
    recommended_action: str

# ===== HEALTH & STATUS =====
class HealthResponse(BaseModel):
    status: str
    timestamp: datetime
    models: Dict[str, str]
    version: str
    
class ModelStatusResponse(BaseModel):
    loaded_models: List[str]
    total_loaded: int
    metadata: Dict[str, Any]