from typing import Optional, Dict, Any
from datetime import datetime
import hashlib


class MockFileProvider:
    def __init__(self):
        self._storage: Dict[str, Dict[str, Any]] = {}

    def upload(
        self,
        file_name: str,
        file_hash: str,
        file_size: int,
        uploaded_by: int
    ) -> Dict[str, Any]:
        file_id = self._generate_file_id()
        file_record = {
            "file_id": file_id,
            "file_name": file_name,
            "file_hash": file_hash,
            "file_size": file_size,
            "uploaded_by": uploaded_by,
            "uploaded_at": datetime.utcnow().isoformat(),
            "storage_path": f"/mock/storage/{file_id}"
        }
        self._storage[file_id] = file_record
        return file_record

    def get_file(self, file_id: str) -> Optional[Dict[str, Any]]:
        return self._storage.get(file_id)

    def verify_hash(self, file_hash: str) -> bool:
        for record in self._storage.values():
            if record["file_hash"] == file_hash:
                return True
        return False

    def _generate_file_id(self) -> str:
        timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S%f")
        return hashlib.md5(timestamp.encode()).hexdigest()[:16]


mock_file_provider = MockFileProvider()
