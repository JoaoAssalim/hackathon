from django.urls import path

from core.custom_auth.api.token_view import CustomAuthToken
from core.artificial_intelligence.urls import urlpatterns as ai_urlpatterns
from core.databases.urls import urlpatterns as databases_urlpatterns

urlpatterns = [
    path('v1/api-token-auth/', CustomAuthToken.as_view())
]

urlpatterns += ai_urlpatterns
urlpatterns += databases_urlpatterns
