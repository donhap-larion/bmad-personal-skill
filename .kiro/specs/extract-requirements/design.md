# Design Document: Extract Requirements

## Overview

The `extract-requirements` command is a data transformation pipeline that reads raw project data (CSV feature lists and context markdown) from `00-data/`, parses and structures the content by milestone, and generates well-formatted requirement documents into `01-requirements/`. It integrates into the existing `story-automator` CLI as a new command following the established command pattern.

The pipeline is deterministic and idempotent — given the same input, it always produces byte-identical output. The architecture follows a functional pipeline pattern: Read → Parse → Transform → Render → Write.

## Architecture

```mermaid
flowchart TD
    A[CLI Entry: extract-requirements] --> B[Source Reader]
    B --> C[CSV Parser]
    B --> D[Context Parser]
    C --> E[Milestone Grouper]
    D --> F[Metadata Store]
    E --> G[Story Transformer]
    F --> G
    G --> H[Markdown Renderer]
    H --> I[File Writer]
    I --> J[README Generator]
    J --> K[Cleanup: remove stale files]

    subgraph "00-data/ (Input)"
        L[rightfile_feature_list.csv]
        M[context.md]
    end

    subgraph "01-requirements/ (Output)"
        N[milestone-1-public-portal.md]
        O[milestone-2-registration-payment.md]
        P[...]
        Q[README.md]
    end

    L --> B
    M --> B
    H --> N
    H --> O
    H --> P
    J --> Q
```

### Pipeline Stages

| Stage | Responsibility | Input | Output |
|-------|---------------|-------|--------|
| Source Reader | Discover and read files from `00-data/` | Directory path | Raw file contents |
| CSV Parser | Parse CSV into structured records with inheritance | Raw CSV text | `list[CsvRecord]` |
| Context Parser | Extract metadata from context.md | Raw markdown text | `ProjectContext` |
| Milestone Grouper | Group records by milestone boundaries | `list[CsvRecord]` | `list[MilestoneGroup]` |
| Story Transformer | Derive user stories and business rules | `MilestoneGroup` + `ProjectContext` | `list[MilestoneDoc]` |
| Markdown Renderer | Render data models to formatted markdown | `MilestoneDoc` | `str` (markdown) |
| File Writer | Write output files atomically | `str` + target path | Files on disk |
| README Generator | Generate index document | `list[MilestoneDoc]` + `ProjectContext` | `str` (markdown) |

## Components and Interfaces

### Module Layout

```
skills/bmad-story-automator/src/story_automator/
├── commands/
│   └── extract_requirements_cmd.py    # CLI command handler
├── extract/
│   ├── __init__.py
│   ├── source_reader.py               # File discovery and reading
│   ├── csv_parser.py                   # CSV parsing with inheritance
│   ├── context_parser.py              # Context.md parsing
│   ├── milestone_grouper.py           # Milestone boundary detection and grouping
│   ├── story_transformer.py           # User story derivation, business rules extraction
│   ├── markdown_renderer.py           # Markdown output formatting
│   ├── readme_generator.py            # README.md index generation
│   └── models.py                      # Data models (dataclasses)
```

### Key Interfaces

```python
# commands/extract_requirements_cmd.py
def cmd_extract_requirements(args: list[str]) -> int:
    """CLI entry point. Args: --input-dir PATH --output-dir PATH"""
    ...

# extract/source_reader.py
def discover_sources(input_dir: Path) -> SourceFiles:
    """Find all .csv and .md files in the input directory."""
    ...

def read_source_file(path: Path) -> str:
    """Read a file as UTF-8, raising EncodingError on failure."""
    ...

# extract/csv_parser.py
def parse_feature_csv(content: str) -> list[CsvRecord]:
    """Parse CSV content into records with field inheritance applied."""
    ...

def detect_milestone_header(row: list[str]) -> MilestoneHeader | None:
    """Check if a row is a milestone boundary. Returns parsed header or None."""
    ...

# extract/context_parser.py
def parse_context(content: str) -> ProjectContext:
    """Extract documentation_name and goal from context markdown."""
    ...

# extract/milestone_grouper.py
def group_by_milestone(records: list[CsvRecord]) -> list[MilestoneGroup]:
    """Group records by milestone, preserving row order."""
    ...

# extract/story_transformer.py
def transform_milestone(group: MilestoneGroup, context: ProjectContext) -> MilestoneDoc:
    """Transform raw records into structured milestone document model."""
    ...

def derive_user_story(record: CsvRecord, epic_name: str) -> str | None:
    """Generate user story text from task and system function overview."""
    ...

def extract_business_rules(system_function_overview: str) -> list[str]:
    """Parse system function overview into business rule bullet items."""
    ...

def infer_role(epic_name: str, feature_name: str) -> str:
    """Map epic/feature context to a user role string."""
    ...

# extract/markdown_renderer.py
def render_milestone_doc(doc: MilestoneDoc) -> str:
    """Render a MilestoneDoc to formatted markdown string."""
    ...

def render_story(story: Story) -> str:
    """Render a single story section."""
    ...

# extract/readme_generator.py
def render_readme(milestones: list[MilestoneDoc], context: ProjectContext) -> str:
    """Generate the README.md index content."""
    ...

# extract/models.py — see Data Models section
```

### CLI Integration

The command registers in `cli.py` following the existing pattern:

```python
# In cli.py commands dict:
"extract-requirements": cmd_extract_requirements,
```

Arguments:
- `--input-dir PATH` (default: `00-data/`)
- `--output-dir PATH` (default: `01-requirements/`)

Output: JSON `{"ok": true, "files": [...], "milestones": N}` on success, or `{"ok": false, "error": "..."}` on failure.

## Data Models

```python
from __future__ import annotations
from dataclasses import dataclass, field


@dataclass(frozen=True)
class SourceFiles:
    """Discovered source files."""
    csv_files: list[Path]
    context_files: list[Path]


@dataclass(frozen=True)
class MilestoneHeader:
    """Parsed milestone boundary row."""
    number: int
    duration_value: str   # e.g., "2"
    duration_unit: str    # e.g., "weeks"
    raw_text: str         # e.g., "Milestone 1 (2 weeks)"


@dataclass
class CsvRecord:
    """A single parsed CSV data row."""
    epic: str
    feature: str
    story: str
    mobile: str          # "Y" or "N" or ""
    task: str
    system_function_overview: str
    row_number: int
    milestone: MilestoneHeader | None = None


@dataclass(frozen=True)
class ProjectContext:
    """Metadata extracted from context.md."""
    project_name: str        # Extracted from H1 heading
    documentation_name: str  # From Documentation_name field
    goal: str                # From Goal field


@dataclass(frozen=True)
class BusinessRule:
    """A single business rule item."""
    text: str
    is_labeled: bool = False  # True if prefixed with "Business Rule:"


@dataclass
class Story:
    """A fully structured story ready for rendering."""
    story_id: str            # e.g., "1.1.1"
    title: str               # e.g., "Global Navigation & Localization"
    user_story: str | None   # Derived user story text
    business_rules: list[str]
    mobile: str              # "Y" or "N" or ""


@dataclass
class Feature:
    """A feature grouping containing stories."""
    feature_id: str          # e.g., "1.1"
    title: str               # e.g., "Public Landing Page"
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
    slug: str                # Kebab-case filename slug
    scope_descriptor: str    # e.g., "Public Portal & Authentication (Landing)"
```

### Parsing Algorithms

**CSV Field Inheritance:**
```
last_epic = ""
last_feature = ""
for each row in milestone_group:
    if row.epic is not empty:
        last_epic = row.epic
    else:
        row.epic = last_epic
    if row.feature is not empty:
        last_feature = row.feature
    else:
        row.feature = last_feature
```

**Milestone Header Detection:**
```regex
^Milestone\s+(\d+)\s*(?:\((\d+)\s+(\w+)\))?$
```

**Business Rules Extraction:**
1. Split system_function_overview by newlines
2. For each line:
   - If starts with `-`, `•`, `*` → keep as bullet with `-` prefix
   - If starts with `N.` (numbered) → convert to `-` prefix
   - If contains "Business Rule:" label → prefix with `- **Business Rule:**`
   - If plain prose (no bullets/numbers found anywhere) → wrap entire text as single `- ` item
3. Preserve conditional logic (`If X, then Y`) as single items
4. Strip leading/trailing whitespace from each rule

**Slug Generation:**
```python
def make_slug(epic_name: str) -> str:
    # "Public Portal & Authentication" → "public-portal-authentication"
    slug = epic_name.lower()
    slug = re.sub(r'[^a-z0-9\s-]', '', slug)
    slug = re.sub(r'\s+', '-', slug.strip())
    slug = re.sub(r'-+', '-', slug)
    return slug
```

**Role Inference Rules:**
| Epic/Feature Pattern | Inferred Role |
|---------------------|---------------|
| Contains "public", "landing", "information", "news", "contact" | "visitor" |
| Contains "registration", "authentication", "payment", "account" | "registered user" |
| Contains "admin", "administration", "panel" | "admin" |
| Default fallback | "user" |

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Source file discovery correctly filters by extension

*For any* directory containing an arbitrary mix of files with various extensions, `discover_sources` SHALL return exactly those files ending in `.csv` as CSV sources and exactly those ending in `.md` as context sources, with no false positives or false negatives.

**Validates: Requirements 1.1, 1.2**

### Property 2: Milestone header detection and parsing

*For any* string matching the pattern "Milestone {N} ({value} {unit})", the `detect_milestone_header` function SHALL correctly identify it as a milestone header and extract the milestone number, duration value, and duration unit. Conversely, *for any* string NOT matching this pattern, the function SHALL return None.

**Validates: Requirements 2.2, 4.3**

### Property 3: CSV field inheritance produces complete records

*For any* sequence of CSV records within a milestone group where the first record has non-empty Epic and Feature fields, after applying the inheritance algorithm, every record in the sequence SHALL have a non-empty Epic and Feature field equal to the most recent explicitly-provided value in source order.

**Validates: Requirements 2.3**

### Property 4: Multi-line CSV content preservation (round-trip)

*For any* string containing embedded newlines, when that string is properly quoted in a CSV cell and parsed by the CSV parser, the resulting record's field value SHALL be identical to the original string (content round-trip).

**Validates: Requirements 2.6**

### Property 5: Context document metadata extraction

*For any* markdown document containing a `Documentation_name:` field and a `Goal:` field with arbitrary non-empty values, `parse_context` SHALL extract both values exactly as they appear in the source, with leading/trailing whitespace trimmed.

**Validates: Requirements 3.1, 3.2**

### Property 6: Milestone grouping preserves source row order

*For any* sequence of CSV records partitioned by milestone headers, after grouping, the records within each milestone group SHALL appear in the same relative order as they appeared in the original CSV. Additionally, milestone groups themselves SHALL be ordered by their appearance in the source.

**Validates: Requirements 4.1, 4.2, 11.3**

### Property 7: Business rules extraction produces correct bullet items

*For any* System Function Overview string containing bullet-point lines (prefixed with `-`, `•`, or `*`), numbered list items (prefixed with `N.`), or "Business Rule:" labeled sections, the `extract_business_rules` function SHALL return one rule item per source item, each prefixed with `- `. For plain prose input with no list markers, the function SHALL return exactly one item wrapping the entire text.

**Validates: Requirements 7.1, 7.2, 7.3, 7.7**

### Property 8: Business rules extraction preserves source content verbatim

*For any* System Function Overview string, all technical specifications (field names, numeric values, error messages, conditional expressions) present in the source SHALL appear character-for-character in the extracted business rule items. The extraction SHALL NOT modify, paraphrase, or reorder content within individual rule items.

**Validates: Requirements 7.4, 7.5**

### Property 9: User story derivation follows format and role inference

*For any* record with non-empty Task and System Function Overview fields, `derive_user_story` SHALL produce output matching the pattern "As a {role}, I want {description}, so that {benefit}" where `{role}` is determined by the epic/feature name keywords according to the defined mapping rules.

**Validates: Requirements 6.1, 6.2**

### Property 10: Rendered milestone document contains required structural elements

*For any* valid `MilestoneDoc` instance, the rendered markdown SHALL contain: (a) an H1 heading matching "# Milestone {N} — {Epic Name} ({Descriptor})", (b) a blockquote section with Duration, Epic, and Scope fields each on their own `>` prefixed line, (c) H2 headings for each Feature, and (d) horizontal rules (`---`) between story sections.

**Validates: Requirements 5.2, 5.3, 5.9, 10.1, 10.2, 10.3**

### Property 11: Rendered story section contains all required components

*For any* valid `Story` instance with a non-empty user story and non-empty business rules, the rendered section SHALL contain: (a) an H3 heading with Story_ID in `Epic.Feature.Story` format, (b) bold `**User Story:**` label followed by story text on the same line, (c) bold `**Business Rules & Logic:**` on its own line, (d) each rule as `- ` prefixed items, and (e) a `**📱 Mobile:** {Y|N}` marker line.

**Validates: Requirements 5.4, 5.5, 5.6, 5.7, 5.8, 10.4, 10.5, 10.6**

### Property 12: README contains all required sections with correct structure

*For any* non-empty list of `MilestoneDoc` instances and a valid `ProjectContext`, the rendered README SHALL contain: (a) the project name and goal, (b) the Documentation_name as source reference, (c) a Document Index table with one row per milestone ordered by milestone number ascending, (d) an Epic Overview table with one row per unique epic ordered by epic number, and (e) a Conventions section.

**Validates: Requirements 9.1, 9.2, 9.3, 9.4**

### Property 13: Pipeline idempotency

*For any* valid set of source files (CSV + context), invoking the full pipeline twice with identical input SHALL produce byte-identical output files. No timestamps, random values, or execution-dependent content SHALL appear in any output.

**Validates: Requirements 11.1, 11.2**

## Error Handling

### Error Categories

| Error Type | Condition | Behavior | Exit Code |
|-----------|-----------|----------|-----------|
| `input_dir_not_found` | `00-data/` directory does not exist | Halt, report error | 1 |
| `no_csv_files` | No `.csv` files in input directory | Halt, report error | 1 |
| `encoding_error` | File contains invalid UTF-8 bytes | Report path + offset, skip file | Continue |
| `inheritance_error` | First row has empty Epic/Feature with no predecessor | Report row number + field | Continue |
| `csv_parse_error` | Malformed CSV quoting/delimiters | Report row number + content, skip row | Continue |
| `context_parse_error` | Context.md has no recognized metadata | Report file + issue | Continue |
| `missing_metadata_warning` | Context.md missing Documentation_name or Goal | Log warning | Continue |
| `no_context_warning` | No `.md` files in input directory | Log warning | Continue |
| `write_error` | Filesystem error during output write | Report path + reason, no partial file | 1 |
| `empty_story_warning` | Story has no Task and no System Function Overview | Log warning, skip user story | Continue |

### Error Reporting Format

All errors/warnings are reported via the JSON output structure:

```python
# Fatal errors (halt pipeline):
{"ok": False, "error": "<error_type>", "detail": "<human-readable message>"}

# Non-fatal issues (continue pipeline):
{"ok": True, "files": [...], "warnings": [
    {"type": "<warning_type>", "location": "<file:line>", "message": "..."}
]}
```

### Atomic Write Strategy

Uses the existing `write_atomic` utility from `core.common`:
1. Write to a temporary file in the same directory
2. `fsync` the file descriptor
3. `os.replace` to atomically move into place
4. On failure, clean up temp file — target is never partially written

## Testing Strategy

### Property-Based Testing

**Library:** [Hypothesis](https://hypothesis.readthedocs.io/) (Python's standard PBT library)

**Configuration:**
- Minimum 100 examples per property test
- Each test tagged with: `# Feature: extract-requirements, Property {N}: {title}`
- Tests use `@given()` decorator with custom strategies for domain types

**Custom Strategies:**
- `csv_records()` — generates valid CsvRecord instances with realistic field content
- `milestone_headers()` — generates valid "Milestone N (X units)" strings
- `system_function_overviews()` — generates text with various formats (bullets, numbered, prose, mixed)
- `project_contexts()` — generates valid context markdown documents
- `milestone_docs()` — generates complete MilestoneDoc instances for rendering tests

### Unit Tests (Example-Based)

Focus on:
- Edge cases: empty inputs, whitespace-only fields, first-row inheritance failure
- Error conditions: missing directory, encoding errors, filesystem failures
- Specific examples from actual data (the rightfile_feature_list.csv)
- Integration: end-to-end pipeline with known input/output pairs

### Test Organization

```
tests/
├── test_extract/
│   ├── test_csv_parser.py           # Properties 2, 3, 4
│   ├── test_context_parser.py       # Property 5
│   ├── test_milestone_grouper.py    # Property 6
│   ├── test_story_transformer.py    # Properties 7, 8, 9
│   ├── test_markdown_renderer.py    # Properties 10, 11
│   ├── test_readme_generator.py     # Property 12
│   ├── test_source_reader.py        # Property 1
│   ├── test_idempotency.py          # Property 13
│   └── test_integration.py          # End-to-end with real data
```

### Test Execution

```bash
# Run all tests
PYTHONPATH=skills/bmad-story-automator/src python3 -m pytest tests/test_extract/ -v

# Run only property tests
PYTHONPATH=skills/bmad-story-automator/src python3 -m pytest tests/test_extract/ -v -m property

# Run with hypothesis statistics
PYTHONPATH=skills/bmad-story-automator/src python3 -m pytest tests/test_extract/ --hypothesis-show-statistics
```

