"""Milestone grouping for the extract-requirements pipeline.

Groups parsed CSV records by their assigned milestone header,
preserving source row order within each group and ordering groups
by their appearance in the source CSV.
"""

from __future__ import annotations

from .models import CsvRecord, MilestoneGroup, MilestoneHeader


def group_by_milestone(records: list[CsvRecord]) -> list[MilestoneGroup]:
    """Group records by milestone, preserving row order.

    Records are grouped by their `.milestone` attribute (assigned during
    CSV parsing). Groups are ordered by their first appearance in the
    source record list. Records within each group retain their original
    source order.

    Records with `milestone=None` are skipped (they have no milestone
    assignment and cannot be grouped).

    Args:
        records: Flat list of CsvRecord instances with milestone assignments.

    Returns:
        List of MilestoneGroup instances ordered by source appearance.
    """
    # Use a dict to preserve insertion order (Python 3.7+)
    # Key: milestone number (unique identifier for each milestone header)
    groups: dict[int, MilestoneGroup] = {}

    for record in records:
        if record.milestone is None:
            continue

        milestone_num = record.milestone.number

        if milestone_num not in groups:
            groups[milestone_num] = MilestoneGroup(
                header=record.milestone,
                records=[],
            )

        groups[milestone_num].records.append(record)

    return list(groups.values())
