import os
import shutil
import uuid
from typing import Optional


class FileStorage:
    def __init__(self, base_dir: Optional[str] = None):
        if base_dir is None:
            base_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "uploads")
        self.base_dir = base_dir
        self.chunks_dir = os.path.join(self.base_dir, "chunks")
        self.files_dir = os.path.join(self.base_dir, "files")
        self._ensure_dirs()

    def _ensure_dirs(self):
        os.makedirs(self.base_dir, exist_ok=True)
        os.makedirs(self.chunks_dir, exist_ok=True)
        os.makedirs(self.files_dir, exist_ok=True)

    def save_chunk(self, upload_id: str, chunk_index: int, data: bytes) -> str:
        chunk_dir = os.path.join(self.chunks_dir, upload_id)
        os.makedirs(chunk_dir, exist_ok=True)
        chunk_path = os.path.join(chunk_dir, f"chunk_{chunk_index}")
        with open(chunk_path, "wb") as f:
            f.write(data)
        return chunk_path

    def merge_chunks(self, upload_id: str, total_chunks: int, filename: str) -> str:
        chunk_dir = os.path.join(self.chunks_dir, upload_id)
        ext = os.path.splitext(filename)[1]
        final_filename = f"{uuid.uuid4().hex}{ext}"
        final_path = os.path.join(self.files_dir, final_filename)
        with open(final_path, "wb") as outfile:
            for i in range(total_chunks):
                chunk_path = os.path.join(chunk_dir, f"chunk_{i}")
                if os.path.exists(chunk_path):
                    with open(chunk_path, "rb") as infile:
                        outfile.write(infile.read())
        shutil.rmtree(chunk_dir, ignore_errors=True)
        return final_path, final_filename

    def get_file_path(self, filename: str) -> Optional[str]:
        file_path = os.path.join(self.files_dir, filename)
        if os.path.exists(file_path):
            return file_path
        return None

    def delete_file(self, filename: str) -> bool:
        file_path = os.path.join(self.files_dir, filename)
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
        return False

    def list_files(self):
        return os.listdir(self.files_dir)


file_storage = FileStorage()
