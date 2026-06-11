"""Story transformer for the extract-requirements pipeline.

Transforms raw CSV records grouped by milestone into structured document
models with derived user stories, extracted business rules, and inferred
user roles.
"""

from __future__ import annotations

import re
import sys

from .models import (
    CsvRecord,
    Epic,
    Feature,
    MilestoneDoc,
    MilestoneGroup,
    ProjectContext,
    Story,
)


def make_slug(epic_name: str) -> str:
    """Generate a kebab-case slug from an epic name.

    Lowercases the name, strips non-alphanumeric characters (except spaces
    and hyphens), replaces whitespace with hyphens, and collapses multiple
    hyphens.

    Examples:
        "Public Portal & Authentication" → "public-portal-authentication"
        "Registration & Payment" → "registration-payment"
    """
    slug = epic_name.lower()
    slug = re.sub(r"[^a-z0-9\s-]", "", slug)
    slug = re.sub(r"\s+", "-", slug.strip())
    slug = re.sub(r"-+", "-", slug)
    return slug


def infer_role(epic_name: str, feature_name: str) -> str:
    """Map epic/feature context to a user role string.

    Uses keyword matching against the combined epic and feature names to
    determine the most appropriate user role. Checks patterns in priority
    order: admin → registered user → visitor → fallback "user".

    Args:
        epic_name: The name of the parent epic.
        feature_name: The name of the parent feature.

    Returns:
        One of: "admin", "registered user", "visitor", or "user".
    """
    combined = (epic_name + " " + feature_name).lower()

    # Admin patterns (check first — most specific)
    if any(kw in combined for kw in ("admin", "administration", "panel")):
        return "admin"

    # Visitor patterns (check before registered user — public-facing wins
    # when both keywords appear, e.g. "Public Portal & Authentication")
    if any(
        kw in combined
        for kw in ("public", "landing", "information", "news", "contact")
    ):
        return "visitor"

    # Registered user patterns
    if any(
        kw in combined
        for kw in ("registration", "authentication", "payment", "account")
    ):
        return "registered user"

    # Default fallback
    return "user"


def extract_business_rules(system_function_overview: str) -> list[str]:
    """Parse system function overview into business rule bullet items.

    Handles multiple input formats:
    - Bullet-point lines (prefixed with `-`, `•`, or `*`)
    - Numbered list items (prefixed with `N.`)
    - "Business Rule:" labeled sections
    - Plain prose (wrapped as a single bullet item)

    Preserves conditional logic (If X, then Y) as single items and
    maintains verbatim technical specifications.

    Args:
        system_function_overview: Raw text from the System Function Overview
            CSV column.

    Returns:
        List of business rule strings, each prefixed with `- `.
        Returns empty list if input is empty or whitespace-only.
    """
    if not system_function_overview or not system_function_overview.strip():
        return []

    lines = system_function_overview.split("\n")
    rules: list[str] = []
    has_list_markers = False

    # First pass: detect if any list markers exist
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        if _is_bullet_line(stripped) or _is_numbered_line(stripped):
            has_list_markers = True
            break

    # Second pass: extract rules
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue

        if _has_business_rule_label(stripped):
            # Extract content after "Business Rule:" label
            rule_text = _extract_business_rule_content(stripped)
            if rule_text:
                rules.append(f"- **Business Rule:** {rule_text}")
            has_list_markers = True
        elif _is_bullet_line(stripped):
            # Remove existing bullet prefix and normalize to `- `
            content = _strip_bullet_prefix(stripped)
            if content:
                rules.append(f"- {content}")
        elif _is_numbered_line(stripped):
            # Remove number prefix and normalize to `- `
            content = _strip_number_prefix(stripped)
            if content:
                rules.append(f"- {content}")
        elif has_list_markers:
            # Non-list line in a document that has list markers — treat as
            # continuation or standalone item
            rules.append(f"- {stripped}")
        # Plain prose without list markers is handled below

    # If no list markers were found anywhere, wrap entire text as single item
    if not has_list_markers and not rules:
        full_text = system_function_overview.strip()
        rules.append(f"- {full_text}")

    return rules


def derive_user_story(record: CsvRecord, epic_name: str) -> str | None:
    """Generate user story text from task and system function overview.

    Produces output in the format:
        "As a {role}, I want {description}, so that {benefit}"

    Where:
    - role is inferred from the epic/feature context
    - description is derived from the Task field
    - benefit is derived from System Function Overview or Epic context

    Args:
        record: The CSV record containing task and SFO data.
        epic_name: The name of the parent epic for role inference.

    Returns:
        A formatted user story string, or None if both Task and
        System Function Overview are empty (with warning logged).
    """
    task = record.task.strip()
    sfo = record.system_function_overview.strip()

    # Both empty → log warning, return None
    if not task and not sfo:
        story_id = _extract_story_id(record.story)
        print(
            f"Warning: empty_story_warning - Story '{story_id}' has no Task "
            f"and no System Function Overview (row {record.row_number})",
            file=sys.stderr,
        )
        return None

    # Infer role from epic and feature context
    role = infer_role(epic_name, record.feature)

    # Derive description from Task field
    if task:
        description = task.rstrip(".")
    else:
        # Task is empty but SFO is not — use SFO as description
        description = _first_sentence(sfo)

    # Derive benefit
    if sfo:
        benefit = _derive_benefit(sfo)
    else:
        # Task non-empty but SFO empty — use generic benefit
        benefit = f"{epic_name} functionality is supported"

    return f"As a {role}, I want {description}, so that {benefit}"


def transform_milestone(
    group: MilestoneGroup, context: ProjectContext
) -> MilestoneDoc:
    """Transform raw records into a structured milestone document model.

    Groups records by Epic number and Feature within the milestone, derives
    user stories, extracts business rules, and builds the complete document
    hierarchy.

    Args:
        group: The milestone group containing header and raw records.
        context: Project-level metadata for enriching the output.

    Returns:
        A fully structured MilestoneDoc ready for rendering.
    """
    epics: list[Epic] = []
    # Track epics and features by their identifiers to group stories
    epic_map: dict[int, Epic] = {}
    feature_map: dict[str, Feature] = {}

    for record in group.records:
        # Parse epic number and name from record
        epic_number, epic_name = _parse_epic_field(record.epic)
        # Parse feature ID and title from record
        feature_id, feature_title = _parse_feature_field(record.feature)
        # Parse story ID and title from record
        story_id, story_title = _parse_story_field(record.story)

        # Get or create Epic
        if epic_number not in epic_map:
            epic = Epic(epic_number=epic_number, name=epic_name, features=[])
            epic_map[epic_number] = epic
            epics.append(epic)
        else:
            epic = epic_map[epic_number]

        # Get or create Feature
        if feature_id not in feature_map:
            feature = Feature(
                feature_id=feature_id, title=feature_title, stories=[]
            )
            feature_map[feature_id] = feature
            epic.features.append(feature)
        else:
            feature = feature_map[feature_id]

        # Derive user story
        user_story = derive_user_story(record, epic_name)

        # Extract business rules
        business_rules = extract_business_rules(
            record.system_function_overview
        )

        # Build story
        story = Story(
            story_id=story_id,
            title=story_title,
            user_story=user_story,
            business_rules=business_rules,
            mobile=record.mobile,
        )
        feature.stories.append(story)

    # Primary epic = first epic encountered
    primary_epic = epics[0] if epics else Epic(epic_number=0, name="", features=[])

    # Slug from primary epic name
    slug = make_slug(primary_epic.name)

    # Scope descriptor = primary epic name
    scope_descriptor = primary_epic.name

    return MilestoneDoc(
        header=group.header,
        primary_epic=primary_epic,
        epics=epics,
        slug=slug,
        scope_descriptor=scope_descriptor,
    )


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------


def _is_bullet_line(line: str) -> bool:
    """Check if a line starts with a bullet marker (-, •, *)."""
    return bool(re.match(r"^[-•*]\s", line))


def _is_numbered_line(line: str) -> bool:
    """Check if a line starts with a numbered list marker (N.)."""
    return bool(re.match(r"^\d+\.\s", line))


def _has_business_rule_label(line: str) -> bool:
    """Check if a line contains a 'Business Rule:' label."""
    return bool(re.search(r"Business\s+Rule\s*:", line, re.IGNORECASE))


def _extract_business_rule_content(line: str) -> str:
    """Extract the content after a 'Business Rule:' label."""
    match = re.search(r"Business\s+Rule\s*:\s*(.*)", line, re.IGNORECASE)
    if match:
        content = match.group(1).strip()
        # Strip any leading bullet prefix from the content
        content = re.sub(r"^[-•*]\s*", "", content)
        return content
    return ""


def _strip_bullet_prefix(line: str) -> str:
    """Remove bullet prefix (-, •, *) and return content."""
    return re.sub(r"^[-•*]\s*", "", line).strip()


def _strip_number_prefix(line: str) -> str:
    """Remove numbered list prefix (N.) and return content."""
    return re.sub(r"^\d+\.\s*", "", line).strip()


def _parse_epic_field(epic_field: str) -> tuple[int, str]:
    """Parse epic field like '1. Public Portal & Authentication'.

    Returns:
        Tuple of (epic_number, epic_name).
    """
    match = re.match(r"^(\d+)\.\s*(.+)$", epic_field.strip())
    if match:
        return int(match.group(1)), match.group(2).strip()
    # Fallback: no number prefix, use 0 and full text
    return 0, epic_field.strip()


def _parse_feature_field(feature_field: str) -> tuple[str, str]:
    """Parse feature field like '1.1. Public Landing Page'.

    Returns:
        Tuple of (feature_id, feature_title).
    """
    match = re.match(r"^([\d.]+)\.\s*(.+)$", feature_field.strip())
    if match:
        return match.group(1), match.group(2).strip()
    # Fallback: no ID prefix
    return "", feature_field.strip()


def _parse_story_field(story_field: str) -> tuple[str, str]:
    """Parse story field like '1.1.1. Global Navigation'.

    Returns:
        Tuple of (story_id, story_title).
    """
    match = re.match(r"^([\d.]+)\.\s*(.+)$", story_field.strip())
    if match:
        return match.group(1), match.group(2).strip()
    # Fallback: no ID prefix
    return "", story_field.strip()


def _extract_story_id(story_field: str) -> str:
    """Extract just the story ID from a story field."""
    match = re.match(r"^([\d.]+)\.", story_field.strip())
    if match:
        return match.group(1)
    return story_field.strip()


def _first_sentence(text: str) -> str:
    """Extract the first sentence or meaningful phrase from text."""
    # Take first line or first sentence (up to period)
    first_line = text.split("\n")[0].strip()
    # Remove bullet/number prefix if present
    first_line = re.sub(r"^[-•*]\s*", "", first_line)
    first_line = re.sub(r"^\d+\.\s*", "", first_line)
    # Trim to first sentence if there's a period
    if ". " in first_line:
        first_line = first_line.split(". ")[0]
    return first_line.rstrip(".")


def _derive_benefit(sfo: str) -> str:
    """Derive a benefit clause from the System Function Overview.

    Takes the first meaningful line/sentence from the SFO as the benefit.
    """
    # Get first non-empty line
    for line in sfo.split("\n"):
        stripped = line.strip()
        if not stripped:
            continue
        # Strip bullet/number prefix
        content = re.sub(r"^[-•*]\s*", "", stripped)
        content = re.sub(r"^\d+\.\s*", "", content)
        content = content.strip()
        if content:
            # Trim to reasonable length and remove trailing period
            if len(content) > 120:
                content = content[:117] + "..."
            return content.rstrip(".")
    return "the system functions correctly"
