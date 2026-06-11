"""Data models for the extract-requirements pipeline.

Immutable value types use @dataclass(frozen=True).
Mutable containers use @dataclass.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class SourceFiles:
    """Discovered source files."""

    csv_files: list[Path]
    context_files: list[Path]


@dataclass(frozen=True)
class MilestoneHeader:
    """Parsed milestone boundary row."""

    number: int
    duration_value: str  # e.g., "2"
    duration_unit: str  # e.g., "weeks"
    raw_text: str  # e.g., "Milestone 1 (2 weeks)"


@dataclass
class CsvRecord:
    """A single parsed CSV data row."""

    epic: str
    feature: str
    story: str
    mobile: str  # "Y" or "N" or ""
    task: str
    system_function_overview: str
    row_number: int
    milestone: MilestoneHeader | None = None


@dataclass(frozen=True)
class ProjectContext:
    """Metadata extracted from context.md."""

    project_name: str  # Extracted from H1 heading
    documentation_name: str  # From Documentation_name field
    goal: str  # From Goal field


@dataclass(frozen=True)
class BusinessRule:
    """A single business rule item."""

    text: str
    is_labeled: bool = False  # True if prefixed with "Business Rule:"


@dataclass
class Story:
    """A fully structured story ready for rendering."""

    story_id: str  # e.g., "1.1.1"
    title: str  # e.g., "Global Navigation & Localization"
    user_story: str | None  # Derived user story text
    business_rules: list[str]
    mobile: str  # "Y" or "N" or ""


@dataclass
class Feature:
    """A feature grouping containing stories."""

    feature_id: str  # e.g., "1.1"
    title: str  # e.g., "Public Landing Page"
    stories: list[Story] = field(default_factory=list)


@dataclass
class Epic:
    """An epic grouping containing features."""

    epic_number: int
    name: str
    features: list[Feature] = field(default_factory=list)


@dataclass
class MilestoneGroup:
    """Raw records grouped under a milestone header."""

    header: MilestoneHeader
    records: list[CsvRecord] = field(default_factory=list)


@dataclass
class MilestoneDoc:
    """A fully structured milestone document ready for rendering."""

    header: MilestoneHeader
    primary_epic: Epic
    epics: list[Epic]
    slug: str  # Kebab-case filename slug
    scope_descriptor: str  # e.g., "Public Portal & Authentication (Landing)"
