"""Source file discovery and reading for the extract-requirements pipeline.

Discovers .csv and .md files in the input directory, reads them as UTF-8,
and reports errors according to the pipeline's error handling conventions.
"""

from __future__ import annotations

import sys
from pathlib import Path

from .models import SourceFiles


class SourceReaderError(Exception):
    """Base exception for source reader errors."""

    def __init__(self, error_type: str, detail: str) -> None:
        super().__init__(detail)
        self.error_type = error_type
        self.detail = detail


class InputDirNotFoundError(SourceReaderError):
    """Raised when the input directory does not exist."""

    def __init__(self, path: Path) -> None:
        super().__init__(
            "input_dir_not_found",
            f"Input directory does not exist: {path}",
        )


class NoCsvFilesError(SourceReaderError):
    """Raised when no .csv files are found in the input directory."""

    def __init__(self, path: Path) -> None:
        super().__init__(
            "no_csv_files",
            f"No .csv files found in input directory: {path}",
        )


class EncodingError(SourceReaderError):
    """Raised when a file contains invalid UTF-8 bytes."""

    def __init__(self, path: Path, offset: int) -> None:
        super().__init__(
            "encoding_error",
            f"Invalid UTF-8 at byte offset {offset} in file: {path}",
        )
        self.path = path
        self.offset = offset


def discover_sources(input_dir: Path) -> SourceFiles:
    """Find all .csv and .md files in the input directory.

    Returns a SourceFiles instance with sorted lists of discovered paths.
    Uses sorted() for deterministic ordering (Requirement 11.3).

    Raises:
        InputDirNotFoundError: If input_dir does not exist.
        NoCsvFilesError: If no .csv files are found.

    Prints a warning to stderr if no .md context files are found.
    """
    if not input_dir.exists() or not input_dir.is_dir():
        raise InputDirNotFoundError(input_dir)

    csv_files = sorted(p for p in input_dir.iterdir() if p.suffix.lower() == ".csv")
    context_files = sorted(p for p in input_dir.iterdir() if p.suffix.lower() == ".md")

    if not csv_files:
        raise NoCsvFilesError(input_dir)

    if not context_files:
        print(
            f"Warning: No .md context files found in {input_dir}",
            file=sys.stderr,
        )

    return SourceFiles(csv_files=csv_files, context_files=context_files)


def read_source_file(path: Path) -> str:
    """Read a file as UTF-8, raising EncodingError on failure.

    Args:
        path: Path to the file to read.

    Returns:
        The file content as a string.

    Raises:
        EncodingError: If the file contains invalid UTF-8 bytes.
            Reports the path and byte offset of the first encoding issue.
    """
    raw = path.read_bytes()
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise EncodingError(path, exc.start) from exc
