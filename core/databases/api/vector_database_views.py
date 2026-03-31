import os
import logging

from drf_yasg import openapi
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from rest_framework.parsers import MultiPartParser

from core.artificial_intelligence.models import Agent
from core.artificial_intelligence.services.rag_service import RAG
from core.databases.services.vector_database_handler import OpenSearchHandler
from core.artificial_intelligence.helpers import validate_file, save_file_locally
from core.databases.serializers.database_serializers import RetrieveContextSerializer

logger = logging.getLogger(__name__)


class VectorDatabaseUploadView(APIView):
    parser_classes = [MultiPartParser]

    @swagger_auto_schema(
        operation_summary="Upload file to vector database",
        manual_parameters=[
            openapi.Parameter(
                name="file",
                in_=openapi.IN_FORM,
                type=openapi.TYPE_FILE,
                required=True,
                description="File to upload",
            )
        ],
        responses={
            200: openapi.Response(description="File saved on vector database"),
            400: openapi.Response(description="Validation error"),
            404: openapi.Response(description="Agent not found"),
        },
    )
    def post(self, request, agent_id):
        logger.info(f"Uploading file to agent: {agent_id}")

        agent = Agent.objects.filter(id=agent_id, user=request.user).first()
        if not agent:
            return Response({"detail": "Agent not found"}, status=status.HTTP_404_NOT_FOUND)

        file = request.FILES.get("file")
        if not file:
            return Response({"detail": "No file provided"}, status=status.HTTP_400_BAD_REQUEST)

        file_path = None
        try:
            file_path = save_file_locally(file)
            validate_file(file_path, file.size)

            rag = RAG()
            rag.load_file_and_embed(index_name=agent.opensearch_index, file_path=file_path)

            return Response(
                {"status": "Success", "message": "File was saved on vector database"},
                status=status.HTTP_200_OK,
            )
        except ValueError as e:
            logger.error(f"Validation error uploading file to agent {agent_id}: {e}")
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"Error uploading file to agent {agent_id}: {e}")
            return Response({"detail": "Internal server error"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        finally:
            if file_path and os.path.exists(file_path):
                os.remove(file_path)


class VectorDatabaseRetrieveView(APIView):
    @swagger_auto_schema(
        operation_summary="Retrieve context from vector database",
        request_body=RetrieveContextSerializer,
        responses={
            200: openapi.Response(description="Retrieved context documents"),
            400: openapi.Response(description="Validation error"),
            404: openapi.Response(description="Agent not found"),
        },
    )
    def post(self, request, agent_id):
        logger.info(f"Retrieving context from agent: {agent_id}")

        agent = Agent.objects.filter(id=agent_id, user=request.user).first()
        if not agent:
            return Response({"detail": "Agent not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = RetrieveContextSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        query = serializer.validated_data["query"]
        top_k = serializer.validated_data["top_k"]

        try:
            rag = RAG()
            content = rag.retrieve_documents_by_similarity(
                index_name=agent.opensearch_index,
                query=query,
                top_k=top_k,
            )
            return Response(content, status=status.HTTP_200_OK)
        except Exception as e:
            logger.error(f"Error retrieving context from agent {agent_id}: {e}")
            return Response({"detail": "Internal server error"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class VectorDatabaseCleanView(APIView):
    @swagger_auto_schema(
        operation_summary="Delete all documents from agent index",
        responses={
            200: openapi.Response(description="All documents deleted"),
            404: openapi.Response(description="Agent not found"),
        },
    )
    def delete(self, request, agent_id):
        logger.info(f"Deleting documents from index of agent: {agent_id}")

        agent = Agent.objects.filter(id=agent_id, user=request.user).first()
        if not agent:
            return Response({"detail": "Agent not found"}, status=status.HTTP_404_NOT_FOUND)

        try:
            opensearch_handler = OpenSearchHandler(index_name=agent.opensearch_index)
            opensearch_handler.clean_index()
            return Response(
                {"status": "Success", "message": "Deleted all documents from agent"},
                status=status.HTTP_200_OK,
            )
        except Exception as e:
            logger.error(f"Error cleaning index for agent {agent_id}: {e}")
            return Response({"detail": "Internal server error"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
