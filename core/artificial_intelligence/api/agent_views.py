import logging
import asyncio

from django.http import StreamingHttpResponse
from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema

from core.artificial_intelligence.models import Agent
from core.artificial_intelligence.serializers.agent_serializers import AgentExecuteSerializer, AgentSerializer
from core.artificial_intelligence.services.agent_service import OrchestratorAgent

logger = logging.getLogger(__name__)


class AgentsAPIView(ModelViewSet):
    queryset = Agent.objects.all()
    serializer_class = AgentSerializer

    def create(self, request, *args, **kwargs):
        serializer = AgentSerializer(
            data=request.data,
            context={"user": request.user, "request": request},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(serializer.data, status=status.HTTP_201_CREATED)


class AgentExecutionsAPIView(APIView):
    serializer_class = AgentSerializer

    agent_id_param = openapi.Parameter(
        name="agent-id",
        in_=openapi.IN_HEADER,
        type=openapi.TYPE_INTEGER,
        required=True,
        description="Agent id (pk) to execute",
    )

    user_id_param = openapi.Parameter(
        name="user-id",
        in_=openapi.IN_HEADER,
        type=openapi.TYPE_INTEGER,
        required=True,
        description="User id (pk) to execute",
    )

    @swagger_auto_schema(
        operation_summary="Execute agent (stream)",
        manual_parameters=[agent_id_param, user_id_param],
        request_body=AgentExecuteSerializer,
        responses={200: "text/event-stream"},
    )
    def post(self, request):
        agent_id = request.headers.get("agent-id")
        user_id = request.headers.get("user-id")

        if not agent_id:
            return Response(
                {"detail": "Missing required header: agent-id"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        
        if not user_id:
            return Response(
                {"detail": "Missing required header: user-id"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        agent_obj = Agent.objects.filter(id=agent_id, user=request.user).first()
        if not agent_obj:
            return Response({"detail": "Agent not found"}, status=status.HTTP_404_NOT_FOUND)

        req = AgentExecuteSerializer(data=request.data)
        req.is_valid(raise_exception=True)
        message = req.validated_data["message"]

        orchestrator = OrchestratorAgent(agent_obj)
        stream_result = orchestrator.execute(message, user_id)

        return Response({"message": stream_result}, status=status.HTTP_200_OK)

class AgentStreamExecutionsAPIView(APIView):
    serializer_class = AgentSerializer

    agent_id_param = openapi.Parameter(
        name="agent-id",
        in_=openapi.IN_HEADER,
        type=openapi.TYPE_INTEGER,
        required=True,
        description="Agent id (pk) to execute",
    )

    @swagger_auto_schema(
        operation_summary="Execute agent (stream)",
        manual_parameters=[agent_id_param],
        request_body=AgentExecuteSerializer,
        responses={200: "text/event-stream"},
    )
    def post(self, request):
        agent_id = request.headers.get("agent-id")
        if not agent_id:
            return Response(
                {"detail": "Missing required header: agent-id"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        agent_obj = Agent.objects.filter(id=agent_id, user=request.user).first()
        if not agent_obj:
            return Response({"detail": "Agent not found"}, status=status.HTTP_404_NOT_FOUND)

        req = AgentExecuteSerializer(data=request.data)
        req.is_valid(raise_exception=True)
        message = req.validated_data["message"]

        orchestrator = OrchestratorAgent(agent_obj)

        async def sse():
            async with orchestrator.agent.run_stream(message) as run:
                async for output in run.stream_text(delta=True):
                    yield f"data: {output}\n\n"
                    await asyncio.sleep(0)

        return StreamingHttpResponse(sse(), content_type='text/event-stream')
