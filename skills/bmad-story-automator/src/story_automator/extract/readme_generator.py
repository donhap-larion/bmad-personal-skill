"""README.md index generation for the extract-requirements pipeline.

Generates the README.md file containing the project header, Document Index
table, Epic Overview table, and Conventions section.
"""

from __future__ import annotations

from .models import MilestoneDoc, ProjectContext


def render_readme(milestones: list[MilestoneDoc], context: ProjectContext) -> str:
    """Generate the README.md index content.

    Args:
        milestones: List of milestone documents (may be empty).
        context: Project metadata extracted from context.md.

    Returns:
        Formatted markdown string for README.md.
    """
    lines: list[str] = []

    # Header section
    lines.append(f"# {context.project_name} — Requirements Documents")
    lines.append("")
    lines.append(f"> **Project:** {context.project_name}  ")
    lines.append(f"> **Goal:** {context.goal}  ")
    lines.append(f"> **Source:** {context.documentation_name}")
    lines.append("")
    lines.append("---")
    lines.append("")

    # Document Index table
    lines.append("## Document Index")
    lines.append("")
    lines.append("| # | Document | Milestone | Duration | Scope |")
    lines.append("|---|----------|-----------|----------|-------|")

    sorted_milestones = sorted(milestones, key=lambda m: m.header.number)
    for ms in sorted_milestones:
        number = ms.header.number
        filename = f"{ms.slug}.md"
        doc_link = f"[{filename}](./{filename})"
        milestone_label = f"Milestone {number}"
        duration = _format_duration(ms.header)
        scope = ms.scope_descriptor
        lines.append(f"| {number} | {doc_link} | {milestone_label} | {duration} | {scope} |")

    lines.append("")
    lines.append("---")
    lines.append("")

    # Epic Overview table
    lines.append("## Epic Overview")
    lines.append("")
    lines.append("| Epic | Name | Primary Milestone(s) |")
    lines.append("|------|------|---------------------|")

    epic_milestones = _collect_epic_milestones(sorted_milestones)
    for epic_number in sorted(epic_milestones.keys()):
        name, ms_numbers = epic_milestones[epic_number]
        ms_labels = ", ".join(f"M{n}" for n in sorted(ms_numbers))
        lines.append(f"| {epic_number} | {name} | {ms_labels} |")

    lines.append("")
    lines.append("---")
    lines.append("")

    # Conventions section
    lines.append("## Conventions")
    lines.append("")
    lines.append("- **Story IDs** follow `Epic.Feature.Story` numbering (e.g., `3.7.1`)")
    lines.append("- **Mobile availability** marked as `📱 Y` or `📱 N` where applicable")
    lines.append("- **Business rules** are presented as bullet-point lists under each story")
    lines.append(
        "- **Validation logic** and **UI specifications** are preserved verbatim from the source CSV"
    )
    lines.append("")

    return "\n".join(lines)


def _format_duration(header) -> str:
    """Format milestone duration as '{value} {unit}' or '—' if absent."""
    if header.duration_value and header.duration_unit:
        return f"{header.duration_value} {header.duration_unit}"
    return "—"


def _collect_epic_milestones(
    sorted_milestones: list[MilestoneDoc],
) -> dict[int, tuple[str, set[int]]]:
    """Collect unique epics and their associated milestone numbers.

    Returns:
        Dict mapping epic_number -> (epic_name, set of milestone numbers).
    """
    epic_map: dict[int, tuple[str, set[int]]] = {}
    for ms in sorted_milestones:
        for epic in ms.epics:
            if epic.epic_number not in epic_map:
                epic_map[epic.epic_number] = (epic.name, set())
            epic_map[epic.epic_number][1].add(ms.header.number)
    return epic_map
