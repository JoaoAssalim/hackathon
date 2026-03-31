from django.urls import path

from core.databases.api.vector_database_views import (
    VectorDatabaseUploadView,
    VectorDatabaseRetrieveView,
    VectorDatabaseCleanView,
)

urlpatterns = [
    path("v1/rag/upload/<int:agent_id>/", VectorDatabaseUploadView.as_view(), name="rag-upload-file"),
    path("v1/rag/retrieve/<int:agent_id>/", VectorDatabaseRetrieveView.as_view(), name="rag-retrieve-context"),
    path("v1/rag/clean/<int:agent_id>/", VectorDatabaseCleanView.as_view(), name="rag-clean-index"),
]
