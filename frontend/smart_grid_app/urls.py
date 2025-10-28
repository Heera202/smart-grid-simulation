from django.urls import path
from django.views.decorators.csrf import csrf_exempt
from . import views

urlpatterns = [
    path('', views.DashboardView.as_view(), name='dashboard'),
    path('price-prediction/', views.PricePredictionView.as_view(), name='price_prediction'),
    path('load-forecast/', views.LoadForecastView.as_view(), name='load_forecast'),
    path('grid-optimization/', views.GridOptimizationView.as_view(), name='grid_optimization'),
    path('grid-balancing/', views.GridBalancingView.as_view(), name='grid_balancing'),
    path('theft-detection/', views.TheftDetectionView.as_view(), name='theft_detection'),
    path('load-shedding/', views.LoadSheddingView.as_view(), name='load_shedding'),
    path('lstm-forecasting/', views.LSTMForecastingView.as_view(), name='lstm_forecasting'),
        # API endpoints - ADD THESE
    path('api/predict/load-shedding/', views.LoadSheddingView.as_view(), name='api_load_shedding'),
    path('api/predict/theft-detection/', views.TheftDetectionAPIView.as_view(), name='api_theft_detection'),
    path('api/detect/theft/', views.BatchTheftDetectionView.as_view(), name='api_batch_theft_detection'),
    path('api/predict/lstm-forecasting/', csrf_exempt(views.LSTMForecastingView.as_view()), name='api_lstm_forecasting'),
    # Health and status
    path('api/health/', views.HealthCheckView.as_view(), name='api_health'),
    path('api/models/status/', views.ModelStatusView.as_view(), name='api_model_status'),
]
