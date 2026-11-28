"""Input preprocessing and data chunking utilities."""


def chunk_bytes(data: bytes, chunk_size: int = 4096) -> list[bytes]:
    """Split raw bytes into fixed-size chunks."""
    raise NotImplementedError("TODO (Người 1): Implement chunk_bytes.")


def chunk_file(file_path: str, chunk_size: int = 4096) -> list[bytes]:
    """Read a file and split its contents into fixed-size byte chunks."""
    raise NotImplementedError("TODO (Người 1): Implement chunk_file.")


def load_records(records: list[str]) -> list[bytes]:
    """Convert a list of string records into UTF-8 encoded byte chunks."""
    raise NotImplementedError("TODO (Người 1): Implement load_records.")
