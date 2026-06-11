"""Context document parser for the extract-requirements pipeline.

Extracts project-level metadata (project name, documentation name, goal)
from a markdown context document.
"""

from __future__ import annotations

import re
import sys

from .models import ProjectContext


class ContextParseError(Exception):
    """Raised when a context document contains no recognized metadata fields."""

    def __init__(self, detail: str) -> None:
        super().__init__(detail)
        self.error_type = "context_parse_error"
        self.detail = detail


def parse_context(content: str) -> ProjectContext:
    """Extract documentation_name and goal from context markdown.

    Parses a markdown context document to extract:
    - Project name from the first H1 heading (line starting with '# ')
    - Documentation_name field value
    - Goal field value

    Missing fields are defaulted to empty string with a warning on stderr.
    If no recognized metadata fields can be found at all, raises ContextParseError.

    Args:
        content: The raw markdown content of the context document.

    Returns:
        A ProjectContext dataclass instance.

    Raises:
        ContextParseError: If no recognized metadata fields can be found.
    """
    project_name = _extract_project_name(content)
    documentation_name = _extract_field(content, "Documentation_name")
    goal = _extract_field(content, "Goal")

    # Check if any metadata was found at all
    if not project_name and not documentation_name and not goal:
        raise ContextParseError(
            "No recognized metadata fields found in context document "
            "(expected H1 heading, Documentation_name, or Goal)"
        )

    # Warn about individual missing fields
    if not documentation_name:
        print(
            "Warning: Context document missing 'Documentation_name' field",
            file=sys.stderr,
        )

    if not goal:
        print(
            "Warning: Context document missing 'Goal' field",
            file=sys.stderr,
        )

    return ProjectContext(
        project_name=project_name,
        documentation_name=documentation_name,
        goal=goal,
    )


def _extract_project_name(content: str) -> str:
    """Extract the project name from the first H1 heading.

    Looks for the first line starting with '# ' and returns the text
    after the '# ' prefix, with leading/trailing whitespace trimmed.
    If the heading contains a colon (e.g., "# Project Context: RightFile"),
    returns the full text after '# '.
    """
    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith("# "):
            return stripped[2:].strip()
    return ""


def _extract_field(content: str, field_name: str) -> str:
    """Extract a labeled field value from markdown content.

    Searches for patterns like:
    - "Field_name: value"
    - "Field_name : value"
    - "**Field_name:** value"
    - "**Field_name :** value"

    The search is case-insensitive for the field name.

    Args:
        content: The markdown content to search.
        field_name: The field label to look for (e.g., "Documentation_name").

    Returns:
        The extracted value with leading/trailing whitespace trimmed,
        or empty string if not found.
    """
    # Pattern matches optional bold markers, the field name, optional space,
    # a colon, optional bold marker closure, and captures the rest of the line
    pattern = (
        r"(?:\*\*)?"  # optional opening bold
        + re.escape(field_name)
        + r"(?:\*\*)?"  # optional closing bold before colon
        + r"\s*:\s*"  # colon with optional surrounding spaces
        + r"(?:\*\*)?"  # optional bold closure after colon
        + r"(.+)"  # capture the value
    )
    match = re.search(pattern, content, re.IGNORECASE)
    if match:
        value = match.group(1).strip()
        # Remove trailing bold markers or punctuation artifacts from bold syntax
        value = re.sub(r"\*\*\s*$", "", value).strip()
        return value
    return ""
