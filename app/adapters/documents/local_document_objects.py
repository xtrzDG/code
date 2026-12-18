"""Filesystem transport for sealed objects when developing without an S3 bucket."""

import os
from collections.abc import Iterable
from pathlib import Path
from tempfile import NamedTemporaryFile

from app.contracts.object_storage import ObjectStorageClientContract
from app.schemas.exceptions.application_errors import ValidationFailedError
from app.schemas.typings.conversations.strings import RecordingStoragePath


class LocalDocumentObjects(ObjectStorageClientContract):
    def __init__(self, directory: Path) -> None:
        self._root = directory.resolve()

    def _file(self, key: RecordingStoragePath) -> Path:
        path = (self._root / str(key)).resolve()
        if not path.is_relative_to(self._root) or path == self._root:
            raise ValidationFailedError("Invalid document path.")
        return path

    def put_object(self, key: RecordingStoragePath, body: bytes) -> None:
        self.put_object_parts(key, (body,))

    def put_object_parts(
        self, key: RecordingStoragePath, parts: Iterable[bytes]
    ) -> None:
        path = self._file(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=path.parent, delete=False) as intermediate:
            try:
                for part in parts:
                    intermediate.write(part)
                intermediate.flush()
                os.replace(intermediate.name, path)
            finally:
                Path(intermediate.name).unlink(missing_ok=True)

    def get_object_range(
        self, key: RecordingStoragePath, first_byte: int, last_byte: int
    ) -> bytes | None:
        try:
            with self._file(key).open("rb") as file:
                file.seek(first_byte)
                return file.read(
                    min(last_byte - first_byte + 1, os.fstat(file.fileno()).st_size)
                )
        except FileNotFoundError:
            return None

    def delete_object(self, key: RecordingStoragePath) -> None:
        self._file(key).unlink(missing_ok=True)
