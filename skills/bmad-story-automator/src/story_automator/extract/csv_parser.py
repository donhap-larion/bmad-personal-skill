"""CSV parser for the extract-requirements pipeline.

Parses Feature List CSV files into structured CsvRecord instances,
handling milestone header detection, field inheritance, and multi-line
content in quoted cells.
"""

from __future__ import annotations

import csv
import io
import logging
import re
from typing import TYPE_CHECKING

from .models import CsvRecord, MilestoneHeader

if TYPE_CHECKING:
    pass

logger = logging.getLogger(__name__)

# Regex for milestone header detection:
# "Milestone 1 (2 weeks)" or "Milestone 3" (without duration)
_MILESTONE_RE = re.compile(r"^Milestone\s+(\d+)\s*(?:\((\d+)\s+(\w+)\))?$")


def detect_milestone_header(row: list[str]) -> MilestoneHeader | None:
    """Check if a row is a milestone boundary.

    A milestone header row has a first cell matching the pattern
    "Milestone {N}" optionally followed by "({value} {unit})" and
    all remaining cells are empty or whitespace.

    Returns:
        Parsed MilestoneHeader if the row is a milestone boundary, else None.
    """
    if not row:
        return None

    first_cell = row[0].strip()
    match = _MILESTONE_RE.match(first_cell)
    if match is None:
        return None

    # All remaining cells must be empty/whitespace
    if any(cell.strip() for cell in row[1:]):
        return None

    number = int(match.group(1))
    duration_value = match.group(2) or ""
    duration_unit = match.group(3) or ""

    return MilestoneHeader(
        number=number,
        duration_value=duration_value,
        duration_unit=duration_unit,
        raw_text=first_cell,
    )


def _is_empty_row(row: list[str]) -> bool:
    """Check if a row is entirely empty or whitespace-only."""
    return all(cell.strip() == "" for cell in row)


def parse_feature_csv(content: str) -> list[CsvRecord]:
    """Parse CSV content into records with field inheritance applied.

    The CSV is expected to have:
    - A header row (skipped)
    - Milestone header rows that start milestone groups
    - Data rows with columns: Epic, Feature, Story, Mobile, Task, System Function Overview
    - Trailing empty columns (ignored)
    - Empty/whitespace-only rows (skipped)

    Field inheritance: if a data row has empty Epic or Feature, the last
    non-empty value from a preceding row in the same milestone group is used.

    Args:
        content: Raw CSV file content as a string.

    Returns:
        List of CsvRecord instances with milestone assignments and
        inherited field values applied.
    """
    records: list[CsvRecord] = []
    reader = csv.reader(io.StringIO(content))

    # Track row numbers (1-indexed, counting the original CSV lines including
    # multi-line fields as a single logical row)
    row_number = 0
    current_milestone: MilestoneHeader | None = None
    last_epic = ""
    last_feature = ""
    header_seen = False

    for row in reader:
        row_number += 1

        # Skip the header row
        if not header_seen:
            header_seen = True
            continue

        # Skip completely empty rows
        if not row or _is_empty_row(row):
            continue

        # Check for milestone header
        milestone = detect_milestone_header(row)
        if milestone is not None:
            current_milestone = milestone
            # Reset inheritance at milestone boundaries
            last_epic = ""
            last_feature = ""
            continue

        # If no milestone has been encountered yet, skip the row
        if current_milestone is None:
            continue

        # Parse data row - extract first 6 columns (rest are trailing empties)
        # Columns: Epic, Feature, Story, Mobile, Task, System Function Overview
        epic = row[0].strip() if len(row) > 0 else ""
        feature = row[1].strip() if len(row) > 1 else ""
        story = row[2].strip() if len(row) > 2 else ""
        mobile = row[3].strip() if len(row) > 3 else ""
        task = row[4].strip() if len(row) > 4 else ""
        system_function_overview = row[5].strip() if len(row) > 5 else ""

        # Apply field inheritance
        if epic:
            last_epic = epic
        else:
            if last_epic:
                epic = last_epic
            else:
                logger.warning(
                    "Row %d: empty Epic field with no preceding value to inherit",
                    row_number,
                )

        if feature:
            last_feature = feature
        else:
            if last_feature:
                feature = last_feature
            else:
                logger.warning(
                    "Row %d: empty Feature field with no preceding value to inherit",
                    row_number,
                )

        record = CsvRecord(
            epic=epic,
            feature=feature,
            story=story,
            mobile=mobile,
            task=task,
            system_function_overview=system_function_overview,
            row_number=row_number,
            milestone=current_milestone,
        )
        records.append(record)

    return records
