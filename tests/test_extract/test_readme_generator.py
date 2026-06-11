"""Tests for the README index generator."""

from story_automator.extract.models import (
    Epic,
    Feature,
    MilestoneDoc,
    MilestoneHeader,
    ProjectContext,
)
from story_automator.extract.readme_generator import render_readme


def _make_context() -> ProjectContext:
    return ProjectContext(
        project_name="TestProject",
        documentation_name="Feature List CSV",
        goal="Extract requirements for testing",
    )


def _make_milestone(
    number: int,
    slug: str,
    scope: str,
    duration_value: str = "2",
    duration_unit: str = "weeks",
    epics: list[Epic] | None = None,
) -> MilestoneDoc:
    header = MilestoneHeader(
        number=number,
        duration_value=duration_value,
        duration_unit=duration_unit,
        raw_text=f"Milestone {number} ({duration_value} {duration_unit})",
    )
    if epics is None:
        epics = [Epic(epic_number=number, name=f"Epic {number}", features=[])]
    return MilestoneDoc(
        header=header,
        primary_epic=epics[0],
        epics=epics,
        slug=slug,
        scope_descriptor=scope,
    )


class TestRenderReadmeHeader:
    """Tests for the header section of the README."""

    def test_contains_project_name_in_h1(self):
        ctx = _make_context()
        result = render_readme([], ctx)
        assert "# TestProject — Requirements Documents" in result

    def test_contains_project_line(self):
        ctx = _make_context()
        result = render_readme([], ctx)
        assert "> **Project:** TestProject" in result

    def test_contains_goal_line(self):
        ctx = _make_context()
        result = render_readme([], ctx)
        assert "> **Goal:** Extract requirements for testing" in result

    def test_contains_source_line(self):
        ctx = _make_context()
        result = render_readme([], ctx)
        assert "> **Source:** Feature List CSV" in result


class TestRenderReadmeDocumentIndex:
    """Tests for the Document Index table."""

    def test_contains_document_index_heading(self):
        ctx = _make_context()
        result = render_readme([], ctx)
        assert "## Document Index" in result

    def test_contains_table_header(self):
        ctx = _make_context()
        result = render_readme([], ctx)
        assert "| # | Document | Milestone | Duration | Scope |" in result

    def test_empty_milestones_produces_header_only_table(self):
        ctx = _make_context()
        result = render_readme([], ctx)
        lines = result.split("\n")
        # Find the table header and separator
        idx = next(i for i, l in enumerate(lines) if "| # | Document" in l)
        # Next line should be separator
        assert lines[idx + 1].startswith("|---")
        # Line after separator should be empty (no data rows)
        assert lines[idx + 2] == ""

    def test_single_milestone_row(self):
        ctx = _make_context()
        ms = _make_milestone(1, "milestone-1-portal", "Public Portal")
        result = render_readme([ms], ctx)
        assert "| 1 | [milestone-1-portal.md](./milestone-1-portal.md) | Milestone 1 | 2 weeks | Public Portal |" in result

    def test_milestones_ordered_by_number(self):
        ctx = _make_context()
        ms3 = _make_milestone(3, "milestone-3-data", "Data")
        ms1 = _make_milestone(1, "milestone-1-portal", "Portal")
        result = render_readme([ms3, ms1], ctx)
        idx1 = result.index("Milestone 1")
        idx3 = result.index("Milestone 3")
        assert idx1 < idx3

    def test_duration_dash_when_missing(self):
        ctx = _make_context()
        ms = _make_milestone(9, "milestone-9-renewal", "Renewal", duration_value="", duration_unit="")
        result = render_readme([ms], ctx)
        assert "| 9 |" in result
        assert "| — |" in result


class TestRenderReadmeEpicOverview:
    """Tests for the Epic Overview table."""

    def test_contains_epic_overview_heading(self):
        ctx = _make_context()
        result = render_readme([], ctx)
        assert "## Epic Overview" in result

    def test_empty_milestones_produces_header_only_epic_table(self):
        ctx = _make_context()
        result = render_readme([], ctx)
        lines = result.split("\n")
        idx = next(i for i, l in enumerate(lines) if "| Epic | Name" in l)
        assert lines[idx + 1].startswith("|---")
        assert lines[idx + 2] == ""

    def test_unique_epics_across_milestones(self):
        ctx = _make_context()
        epic1 = Epic(epic_number=1, name="Portal", features=[])
        epic2 = Epic(epic_number=2, name="Auth", features=[])
        ms1 = _make_milestone(1, "milestone-1-portal", "Portal", epics=[epic1])
        ms2 = _make_milestone(2, "milestone-2-auth", "Auth", epics=[epic1, epic2])
        result = render_readme([ms1, ms2], ctx)
        assert "| 1 | Portal | M1, M2 |" in result
        assert "| 2 | Auth | M2 |" in result

    def test_epics_ordered_by_number(self):
        ctx = _make_context()
        epic3 = Epic(epic_number=3, name="Data", features=[])
        epic1 = Epic(epic_number=1, name="Portal", features=[])
        ms = _make_milestone(1, "milestone-1-all", "All", epics=[epic3, epic1])
        result = render_readme([ms], ctx)
        idx1 = result.index("| 1 | Portal")
        idx3 = result.index("| 3 | Data")
        assert idx1 < idx3


class TestRenderReadmeConventions:
    """Tests for the Conventions section."""

    def test_contains_conventions_heading(self):
        ctx = _make_context()
        result = render_readme([], ctx)
        assert "## Conventions" in result

    def test_contains_story_id_convention(self):
        ctx = _make_context()
        result = render_readme([], ctx)
        assert "`Epic.Feature.Story`" in result

    def test_contains_mobile_convention(self):
        ctx = _make_context()
        result = render_readme([], ctx)
        assert "📱 Y" in result
        assert "📱 N" in result

    def test_contains_business_rules_convention(self):
        ctx = _make_context()
        result = render_readme([], ctx)
        assert "bullet-point lists" in result


class TestRenderReadmeGeneral:
    """General tests for the README rendering."""

    def test_ends_with_newline(self):
        ctx = _make_context()
        result = render_readme([], ctx)
        assert result.endswith("\n")

    def test_contains_horizontal_rules(self):
        ctx = _make_context()
        result = render_readme([], ctx)
        assert result.count("---") >= 3
