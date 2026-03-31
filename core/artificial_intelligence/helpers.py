import os
import uuid
import shutil

from core.artificial_intelligence.loaders.loader import FileLoader
from core.databases.services.vector_database_handler import OpenSearchHandler

def validate_file(file_path, file_size):
    if file_size > 30 * 10000000:
        raise ValueError("File size is bigger than 30MB")

    file_loader = FileLoader(file_path)

    if not file_loader._get_loader():
        raise ValueError("Invalid file type")
        

def save_file_locally(file):
    MEDIA_PATH = "media/"

    if not os.path.exists(MEDIA_PATH):
        os.mkdir(MEDIA_PATH)

    file_name = getattr(file, "name", getattr(file, "filename", "upload"))
    local_file_path = f"{MEDIA_PATH}{file_name}"

    with open(local_file_path, "wb") as buffer:
        if hasattr(file, "chunks"):
            for chunk in file.chunks():
                buffer.write(chunk)
        else:
            shutil.copyfileobj(file.file, buffer)

    return local_file_path

def create_opensearch_index() -> tuple[str, OpenSearchHandler]:
    index_name = f"agentic-{uuid.uuid4()}"
    handler = OpenSearchHandler(index_name=index_name)
    handler.create_index()
    return index_name