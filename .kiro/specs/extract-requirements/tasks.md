# Implementation Plan: Extract Requirements

## Overview

Implement the `extract-requirements` command as a data transformation pipeline that reads raw project data (CSV feature lists and context markdown) from `00-data/`, parses and structures the content by milestone, and generates well-formatted requirement documents into `01-requirements/`. The pipeline integrates into the existing `story-automator` CLI following the established command pattern: Read → Parse → Transform → Render → Write.

## Tasks

- [x] 1. Set up module structure and data models
  - [x] 1.1 Create the `extract/` package with `__init__.py` and `models.py`
    - Create `skills/bmad-story-automator/src/story_automator/extract/__init__.py`
    - Create `skills/bmad-story-automator/src/story_automator/extract/models.py` with all dataclasses: `SourceFiles`, `MilestoneHeader`, `CsvRecord`, `ProjectContext`, `BusinessRule`, `Story`, `Feature`, `Epic`, `MilestoneGroup`, `MilestoneDoc`
    - Use `@dataclass(frozen=True)` for immutable value types and `@dataclass` for mutable containers as specified in the design
    - _Requirements: 2.1, 4.1, 5.7_

- [x] 2. Implement source reader
  - [x] 2.1 Create `extract/source_reader.py` with file discovery and reading functions
    - Implement `discover_sources(input_dir: Path) -> SourceFiles` to find `.csv` and `.md` files
    - Implement `read_source_file(path: Path) -> str` to read UTF-8 content with encoding error reporting
    - Handle `input_dir_not_found` and `no_csv_files` fatal errors
    - Handle `encoding_error` non-fatal errors (skip file, report path + offset)
    - Handle `no_context_warning` when no `.md` files found
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5_

  - [ ]* 2.2 Write property test for source file discovery
    - **Property 1: Source file discovery correctly filters by extension**
    - **Validates: Requirements 1.1, 1.2**

  - [ ]* 2.3 Write unit tests for source reader error handling
    - Test missing directory, no CSV files, encoding errors, no context files
    - _Requirements: 1.3, 1.4, 1.5_

- [x] 3. Implement CSV parser
  - [x] 3.1 Create `extract/csv_parser.py` with CSV parsing and milestone detection
    - Implement `parse_feature_csv(content: str) -> list[CsvRecord]` with field inheritance
    - Implement `detect_milestone_header(row: list[str]) -> MilestoneHeader | None` using regex pattern `^Milestone\s+(\d+)\s*(?:\((\d+)\s+(\w+)\))?$`
    - Apply field inheritance algorithm: carry forward last non-empty Epic/Feature values
    - Handle malformed CSV rows (report and skip)
    - Preserve multi-line content in quoted CSV cells
    - Skip empty/whitespace-only rows within milestone groups
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 4.5_

  - [ ]* 3.2 Write property test for milestone header detection
    - **Property 2: Milestone header detection and parsing**
    - **Validates: Requirements 2.2, 4.3**

  - [ ]* 3.3 Write property test for CSV field inheritance
    - **Property 3: CSV field inheritance produces complete records**
    - **Validates: Requirements 2.3**

  - [ ]* 3.4 Write property test for multi-line CSV content preservation
    - **Property 4: Multi-line CSV content preservation (round-trip)**
    - **Validates: Requirements 2.6**

- [x] 4. Implement context parser
  - [x] 4.1 Create `extract/context_parser.py` with metadata extraction
    - Implement `parse_context(content: str) -> ProjectContext` to extract `Documentation_name`, `Goal`, and project name (from H1 heading)
    - Handle missing fields with warnings
    - Handle unparseable context documents with error reporting
    - _Requirements: 3.1, 3.2, 3.3, 3.4_

  - [ ]* 4.2 Write property test for context metadata extraction
    - **Property 5: Context document metadata extraction**
    - **Validates: Requirements 3.1, 3.2**

- [x] 5. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 6. Implement milestone grouper
  - [x] 6.1 Create `extract/milestone_grouper.py` with grouping logic
    - Implement `group_by_milestone(records: list[CsvRecord]) -> list[MilestoneGroup]`
    - Preserve source row order within each group
    - Preserve milestone group ordering by source appearance
    - Associate duration values with milestone groups
    - Identify primary epic for each milestone (first Epic encountered)
    - _Requirements: 4.1, 4.2, 4.3, 4.4_

  - [ ]* 6.2 Write property test for milestone grouping order preservation
    - **Property 6: Milestone grouping preserves source row order**
    - **Validates: Requirements 4.1, 4.2, 11.3**

- [x] 7. Implement story transformer
  - [x] 7.1 Create `extract/story_transformer.py` with transformation logic
    - Implement `transform_milestone(group: MilestoneGroup, context: ProjectContext) -> MilestoneDoc`
    - Implement `derive_user_story(record: CsvRecord, epic_name: str) -> str | None` with format "As a {role}, I want {description}, so that {benefit}"
    - Implement `extract_business_rules(system_function_overview: str) -> list[str]` handling bullets, numbered lists, labeled sections, and plain prose
    - Implement `infer_role(epic_name: str, feature_name: str) -> str` with pattern-based role mapping (visitor, registered user, admin, user)
    - Implement slug generation: `make_slug(epic_name: str) -> str`
    - Handle `empty_story_warning` when Task and System Function Overview are both empty
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 7.7_

  - [ ]* 7.2 Write property test for business rules extraction
    - **Property 7: Business rules extraction produces correct bullet items**
    - **Validates: Requirements 7.1, 7.2, 7.3, 7.7**

  - [ ]* 7.3 Write property test for business rules content preservation
    - **Property 8: Business rules extraction preserves source content verbatim**
    - **Validates: Requirements 7.4, 7.5**

  - [ ]* 7.4 Write property test for user story derivation
    - **Property 9: User story derivation follows format and role inference**
    - **Validates: Requirements 6.1, 6.2**

- [x] 8. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 9. Implement markdown renderer
  - [x] 9.1 Create `extract/markdown_renderer.py` with document rendering
    - Implement `render_milestone_doc(doc: MilestoneDoc) -> str` producing complete milestone markdown
    - Implement `render_story(story: Story) -> str` rendering individual story sections
    - Produce H1 heading: `# Milestone {N} — {Epic Name} ({Descriptor})`
    - Produce blockquote metadata: Duration, Epic, Scope each on `>` prefixed lines
    - Produce H2 headings for Feature groups
    - Produce H3 headings with Story_ID in `Epic.Feature.Story` format
    - Format User Story with bold `**User Story:**` label on same line
    - Format Business Rules with bold `**Business Rules & Logic:**` heading and `-` prefixed items
    - Include `**📱 Mobile:** {Y|N}` marker line
    - Use horizontal rules (`---`) between story sections
    - Enforce consistent spacing: one blank line between sections
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7, 5.8, 5.9, 10.1, 10.2, 10.3, 10.4, 10.5, 10.6_

  - [ ]* 9.2 Write property test for milestone document structure
    - **Property 10: Rendered milestone document contains required structural elements**
    - **Validates: Requirements 5.2, 5.3, 5.9, 10.1, 10.2, 10.3**

  - [ ]* 9.3 Write property test for story section components
    - **Property 11: Rendered story section contains all required components**
    - **Validates: Requirements 5.4, 5.5, 5.6, 5.7, 5.8, 10.4, 10.5, 10.6**

- [x] 10. Implement README generator
  - [x] 10.1 Create `extract/readme_generator.py` with index generation
    - Implement `render_readme(milestones: list[MilestoneDoc], context: ProjectContext) -> str`
    - Include project name and goal from context
    - Include Documentation_name as source reference
    - Generate Document Index table (one row per milestone, ordered by number ascending)
    - Generate Epic Overview table (one row per unique epic, ordered by epic number ascending)
    - Include Conventions section (Story_ID format, Mobile markers, Business Rules format)
    - Handle empty milestones case (header-only tables)
    - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5_

  - [ ]* 10.2 Write property test for README structure
    - **Property 12: README contains all required sections with correct structure**
    - **Validates: Requirements 9.1, 9.2, 9.3, 9.4**

- [ ] 11. Implement file writer and CLI command
  - [x] 11.1 Create CLI command handler `commands/extract_requirements_cmd.py`
    - Implement `cmd_extract_requirements(args: list[str]) -> int`
    - Parse `--input-dir` (default: `00-data/`) and `--output-dir` (default: `01-requirements/`) arguments
    - Orchestrate the full pipeline: discover → read → parse → group → transform → render → write
    - Output JSON result: `{"ok": true, "files": [...], "milestones": N}` on success
    - Output JSON error: `{"ok": false, "error": "..."}` on failure
    - Create output directory if it doesn't exist
    - Use atomic writes via the existing `write_atomic` utility from `core.common`
    - Remove stale milestone files not in the current generated set
    - Write all files as UTF-8 without BOM
    - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5, 8.6, 11.1, 11.2_

  - [x] 11.2 Register the command in `cli.py`
    - Add `"extract-requirements": cmd_extract_requirements` to the commands dict
    - Add import for `cmd_extract_requirements` from `.commands.extract_requirements_cmd`
    - Add `"extract-requirements"` to the usage output command list
    - _Requirements: (CLI integration as specified in design)_

  - [ ] 11.3 Write property test for pipeline idempotency
    - **Property 13: Pipeline idempotency**
    - **Validates: Requirements 11.1, 11.2**

- [x] 12. Integration testing and final checkpoint
  - [ ]* 12.1 Write integration tests with real data
    - Test end-to-end pipeline using the existing `00-data/rightfile_feature_list.csv` and `00-data/context.md`
    - Verify output matches expected structure and formatting
    - Verify README generation with correct links and tables
    - Verify stale file cleanup behavior
    - _Requirements: 8.6, 11.1, 11.2, 11.3_

  - [x] 12.2 Final checkpoint - Ensure all tests pass
    - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation
- Property tests validate universal correctness properties from the design's Correctness Properties section
- Unit tests validate specific examples and edge cases
- The implementation uses the existing `write_atomic` utility from `core.common` for safe file writes
- All modules live under `skills/bmad-story-automator/src/story_automator/extract/`
- Tests live under `tests/test_extract/` following the design's test organization
- Run tests with: `PYTHONPATH=skills/bmad-story-automator/src python3 -m pytest tests/test_extract/ -v`

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["1.1"] },
    { "id": 1, "tasks": ["2.1", "4.1"] },
    { "id": 2, "tasks": ["2.2", "2.3", "3.1", "4.2"] },
    { "id": 3, "tasks": ["3.2", "3.3", "3.4", "6.1"] },
    { "id": 4, "tasks": ["6.2", "7.1"] },
    { "id": 5, "tasks": ["7.2", "7.3", "7.4", "9.1"] },
    { "id": 6, "tasks": ["9.2", "9.3", "10.1"] },
    { "id": 7, "tasks": ["10.2", "11.1"] },
    { "id": 8, "tasks": ["11.2", "11.3"] },
    { "id": 9, "tasks": ["12.1"] }
  ]
}
```
