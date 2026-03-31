from rest_framework import routers

from django.urls import path

from core.artificial_intelligence.api.agent_views import (
    AgentExecutionsAPIView,
    AgentsAPIView,
    AgentStreamExecutionsAPIView
)

router = routers.SimpleRouter()
router.register(r'v1/agents', AgentsAPIView, basename="agents")
urlpatterns = router.urls

urlpatterns += [
    path("v1/agents/execute/completion/", AgentExecutionsAPIView.as_view(), name="agent-execute"),
    path("v1/agents/execute/stream/", AgentStreamExecutionsAPIView.as_view(), name="agent-execute-stream")
]
