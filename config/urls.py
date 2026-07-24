from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Passes all '/api/...' traffic down to api/urls.py
    path('api/', include('api.urls')),
]