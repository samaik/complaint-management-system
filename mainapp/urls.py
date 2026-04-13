from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    path('django-admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('complaints/', include('complaints.urls')),
    path('chatbot/', include('chatbot.urls')),
    path('', include('accounts.urls_home')),
]
