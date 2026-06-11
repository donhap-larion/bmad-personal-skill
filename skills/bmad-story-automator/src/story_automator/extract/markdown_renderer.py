"""Markdown renderer for milestone requirement documents.

Renders MilestoneDoc and Story data models into formatted markdown strings
matching the established output format in 01-requirements/.
"""

from __future__ import annotations

from .models import Feature, MilestoneDoc, Story


def render_story(story: Story) -> str:
    """Render a single story section.

    Produces an H3 heading with story_id and title, followed by optional
    user story, business rules, and mobile marker sections.

    Args:
        story: A fully structured Story instance.

    Returns:
        Formatted markdown string for the story section.
    """
    lines: list[str] = []

    # H3 heading
    lines.append(f"### {story.story_id} {story.title}")
    lines.append("")

    # User Story (omit if None)
    if story.user_story is not None:
        lines.append(f"**User Story:** {story.user_story}")
        lines.append("")

    # Business Rules (omit section entirely if empty)
    if story.business_rules:
        lines.append("**Business Rules & Logic:**")
        lines.append("")
        for rule in story.business_rules:
            lines.append(f"- {rule}")
        lines.append("")

    # Mobile marker (omit if empty string)
    if story.mobile:
        lines.append(f"**📱 Mobile:** {story.mobile}")
        lines.append("")

    return "\n".join(lines)


def render_milestone_doc(doc: MilestoneDoc) -> str:
    """Render a MilestoneDoc to formatted markdown string.

    Produces the complete milestone document including H1 heading,
    blockquote metadata, and all feature/story sections.

    Args:
        doc: A fully structured MilestoneDoc instance.

    Returns:
        Complete formatted markdown string for the milestone document.
    """
    lines: list[str] = []

    # H1 heading
    lines.append(
        f"# Milestone {doc.header.number} — "
        f"{doc.primary_epic.name} ({doc.scope_descriptor})"
    )
    lines.append("")

    # Blockquote metadata
    duration = f"{doc.header.duration_value} {doc.header.duration_unit}"
    lines.append(f"> **Duration:** {duration}  ")
    lines.append(
        f"> **Epic:** {doc.primary_epic.epic_number} — {doc.primary_epic.name}  "
    )
    lines.append(f"> **Scope:** {doc.scope_descriptor}")
    lines.append("")

    # Collect all features across all epics in order
    all_features: list[Feature] = []
    for epic in doc.epics:
        all_features.extend(epic.features)

    # Collect all stories across all features for inter-story separator logic
    all_story_sections: list[tuple[Feature, int]] = []
    for feature in all_features:
        for story_idx in range(len(feature.stories)):
            all_story_sections.append((feature, story_idx))

    # Render: horizontal rule before first feature, then features with stories
    # separated by horizontal rules between story blocks
    if all_features:
        lines.append("---")
        lines.append("")

        for feat_idx, feature in enumerate(all_features):
            # H2 heading for feature
            lines.append(f"## {feature.feature_id} {feature.title}")
            lines.append("")

            for story_idx, story in enumerate(feature.stories):
                lines.append(render_story(story))

                # Determine if we need a horizontal rule after this story
                # Rule: HR between stories, not after the last story in the document
                is_last_story_in_feature = story_idx == len(feature.stories) - 1
                is_last_feature = feat_idx == len(all_features) - 1

                if is_last_story_in_feature and is_last_feature:
                    # Last story in the entire document — no trailing HR
                    pass
                else:
                    lines.append("---")
                    lines.append("")

    # Join and ensure final newline
    result = "\n".join(lines)
    # Remove any trailing whitespace/newlines and add exactly one final newline
    result = result.rstrip("\n") + "\n"

    return result
