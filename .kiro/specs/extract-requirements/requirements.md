# Requirements Document

## Introduction

The Extract Requirements feature is a pipeline/tool that automates the extraction and structuring of requirements from raw source data (CSV feature lists, context documents) stored in `00-data/`. It parses the input, organizes content by milestone, and outputs structured requirement documents into `01-requirements/` following the established conventions (User Story format, Business Rules, Mobile availability markers, Epic/Scope metadata, and duration estimates).

## Glossary

- **Extractor**: The pipeline/tool responsible for reading, parsing, and transforming raw data into structured requirement documents
- **Source_Data**: Raw input files located in `00-data/`, including CSV feature lists and context markdown documents
- **Feature_List_CSV**: The CSV file containing Epics, Features, Stories, Tasks, and System Function Overview columns organized by milestone
- **Context_Document**: A markdown file providing project-level metadata (documentation name, project goal)
- **Milestone_Document**: A structured markdown output file representing all requirements for a single milestone
- **Story_ID**: A hierarchical identifier following `Epic.Feature.Story` numbering convention (e.g., `3.7.1`)
- **Business_Rules**: Bullet-point lists of logic, validation, and behavioral specifications extracted from the CSV's "System function overview" column
- **Mobile_Marker**: A `📱 Y` or `📱 N` indicator denoting whether a story is available on the mobile app

## Requirements

### Requirement 1: Read Source Data from Input Directory

**User Story:** As a developer, I want the Extractor to read all source files from the `00-data/` directory, so that the pipeline can process raw inputs without manual file selection.

#### Acceptance Criteria

1. WHEN the Extractor is invoked, THE Extractor SHALL read all files matching the `*.csv` extension from the `00-data/` directory and treat them as Feature_List_CSV sources
2. WHEN the Extractor is invoked, THE Extractor SHALL read all files matching the `*.md` extension from the `00-data/` directory and treat them as Context_Document sources
3. IF the `00-data/` directory does not exist or contains no `.csv` files, THEN THE Extractor SHALL halt processing and report an error indicating that at least one Feature_List_CSV file is required
4. IF a source file contains encoding errors when read as UTF-8, THEN THE Extractor SHALL report the file path and byte offset of the first encoding issue and skip that file
5. IF the `00-data/` directory contains no `.md` context files, THEN THE Extractor SHALL log a warning and continue processing with only the CSV data

---

### Requirement 2: Parse Feature List CSV

**User Story:** As a developer, I want the Extractor to parse the Feature List CSV into structured records, so that each row is correctly mapped to its milestone, epic, feature, story, and associated metadata.

#### Acceptance Criteria

1. WHEN a Feature_List_CSV containing a header row and at least one data row is provided, THE Extractor SHALL parse each data row into a record containing Epic, Feature, Story, Mobile availability, Task, and System Function Overview fields
2. WHEN a row is encountered where the first cell matches the pattern "Milestone {N} ({duration})" and all remaining cells are empty, THE Extractor SHALL treat it as a milestone header and assign all subsequent data rows to that milestone until the next milestone header is found
3. WHEN a CSV row has empty Epic or Feature cells, THE Extractor SHALL inherit the most recent non-empty Epic and Feature values from preceding rows within the same milestone group
4. IF the first data row within a milestone group has an empty Epic or Feature cell and no preceding non-empty value exists to inherit, THEN THE Extractor SHALL report the row number and the field name that cannot be inherited
5. IF a CSV row contains malformed quoting or delimiter issues, THEN THE Extractor SHALL report the row number and raw content of the problematic row and continue processing subsequent rows
6. THE Extractor SHALL preserve multi-line field content (including embedded newlines within quoted CSV cells) when parsing the System Function Overview column

---

### Requirement 3: Parse Context Document

**User Story:** As a developer, I want the Extractor to parse the context markdown document, so that project-level metadata (documentation name, project goal) is available for inclusion in output documents.

#### Acceptance Criteria

1. WHEN a valid Context_Document is provided, THE Extractor SHALL extract the documentation name from the `Documentation_name` labeled field and make it available for inclusion in downstream output documents
2. WHEN a valid Context_Document is provided, THE Extractor SHALL extract the project goal from the `Goal` labeled field and make it available for inclusion in downstream output documents
3. IF the Context_Document is missing the `Documentation_name` field or the `Goal` field (absent or empty value), THEN THE Extractor SHALL log a warning identifying which field is missing and continue processing with the remaining available metadata
4. IF the Context_Document cannot be parsed as valid markdown or contains no recognized metadata fields, THEN THE Extractor SHALL report an error identifying the file and the parsing issue

---

### Requirement 4: Structure Data by Milestone

**User Story:** As a developer, I want the Extractor to group parsed records by milestone, so that each milestone's requirements are organized together for output.

#### Acceptance Criteria

1. WHEN all CSV records are parsed, THE Extractor SHALL group records by their assigned milestone, where a milestone boundary is identified by a row whose first column matches the pattern "Milestone {N}" (optionally followed by a parenthetical duration) and whose remaining columns are empty
2. THE Extractor SHALL preserve the row-order of Epics, Features, and Stories within each milestone group as they appear sequentially in the source CSV
3. WHEN a milestone header row includes a parenthetical duration estimate matching the pattern "({value} {unit})" (e.g., "2 weeks", "3 Weeks"), THE Extractor SHALL extract the numeric value and time unit and associate them with that milestone group
4. WHEN a milestone group contains records belonging to one or more Epics, THE Extractor SHALL associate the first Epic encountered in that group as the primary Epic scope for the milestone
5. IF empty or whitespace-only rows appear between records within a milestone group, THEN THE Extractor SHALL skip those rows without creating records and without breaking the current milestone grouping

---

### Requirement 5: Generate Milestone Requirement Documents

**User Story:** As a developer, I want the Extractor to generate one structured markdown file per milestone, so that the output matches the established format in `01-requirements/`.

#### Acceptance Criteria

1. THE Extractor SHALL generate one markdown file per milestone using the naming convention `milestone-{N}-{slug}.md` where `{N}` is the milestone number and `{slug}` is a kebab-case descriptor derived from the primary Epic name by lowercasing and replacing spaces and special characters with hyphens
2. WHEN generating a Milestone_Document, THE Extractor SHALL include an H1 heading in the format "# Milestone {N} — {Epic Name} ({Descriptor})" followed by the duration estimate
3. WHEN generating a Milestone_Document, THE Extractor SHALL include Epic and Scope metadata in a blockquote (`>` prefix) immediately below the H1 heading, including Duration, Epic identifier, and Scope fields
4. WHEN generating a story section, THE Extractor SHALL output an H3 heading with the Story_ID and story title, followed by a User Story statement in the format: "As a [role], I want [feature], so that [benefit]"
5. WHEN generating a story section, THE Extractor SHALL output Business_Rules as a bullet-point list under a bold "**Business Rules & Logic:**" sub-heading
6. WHEN a story has Mobile availability data, THE Extractor SHALL append a Mobile_Marker line (`**📱 Mobile:** Y` or `**📱 Mobile:** N`) after the Business Rules section
7. THE Extractor SHALL use Story_ID numbering following the `Epic.Feature.Story` convention as H3 section headings
8. THE Extractor SHALL separate each story section with a horizontal rule (`---`)
9. THE Extractor SHALL group stories under their parent Feature as H2 sections (e.g., "## 1.1 Public Landing Page")

---

### Requirement 6: Derive User Stories from Raw Data

**User Story:** As a developer, I want the Extractor to synthesize User Story statements from the CSV's task and system function data, so that each story has a well-formed narrative description.

#### Acceptance Criteria

1. WHEN a story record contains both a non-empty Task field and a non-empty System Function Overview field, THE Extractor SHALL generate a User Story in the format "As a [inferred role], I want [feature description derived from the Task field], so that [benefit derived from the System Function Overview field or Epic context]"
2. WHEN inferring the user role, THE Extractor SHALL map the story's Epic and Feature context to a role using these rules: stories under public-facing features (e.g., landing pages, information pages) SHALL use "visitor"; stories under registration or authenticated features SHALL use "registered user"; stories under administration features SHALL use "admin"
3. IF a story record contains a non-empty Task field but an empty System Function Overview field, THEN THE Extractor SHALL derive the feature description from the Task field and use a generic benefit statement based on the parent Epic name
4. IF a story record contains an empty Task field and empty System Function Overview field, THEN THE Extractor SHALL log a warning identifying the Story_ID and produce no User Story statement for that record
5. IF a story's System Function Overview data contains no actionable outcome from which to derive a benefit clause, THEN THE Extractor SHALL use a generic benefit in the format "so that [Epic name] functionality is supported" and log a warning identifying the Story_ID

---

### Requirement 7: Extract Business Rules from System Function Overview

**User Story:** As a developer, I want the Extractor to parse the System Function Overview column into structured business rules, so that validation logic and UI specifications are preserved.

#### Acceptance Criteria

1. WHEN the System Function Overview field contains bullet-point content (lines starting with `-`, `•`, or `*`), THE Extractor SHALL preserve each bullet as a separate business rule item formatted with `-` prefix in the output
2. WHEN the System Function Overview field contains numbered list content (lines starting with `1.`, `2.`, etc.), THE Extractor SHALL convert each numbered item to a bullet-point business rule item formatted with `-` prefix in the output
3. WHEN the System Function Overview field contains "Business Rule" labeled sections (text following a "Business Rule" or "Business Rule:" header), THE Extractor SHALL extract and format them as distinct rule entries prefixed with "- **Business Rule:**"
4. THE Extractor SHALL preserve verbatim technical specifications (field names, error messages, numeric thresholds) from the source data within business rule items
5. WHEN the System Function Overview contains nested or conditional logic (e.g., "If X, then Y"), THE Extractor SHALL preserve the conditional structure as a single business rule item
6. IF the System Function Overview field is empty or contains only whitespace, THEN THE Extractor SHALL omit the "Business Rules & Logic" section for that story
7. WHEN the System Function Overview field contains plain prose without bullet points, numbered lists, or labeled sections, THE Extractor SHALL wrap the entire text as a single business rule bullet item

---

### Requirement 8: Write Output to Requirements Directory

**User Story:** As a developer, I want the Extractor to write generated milestone documents to the `01-requirements/` directory, so that outputs are stored in the correct location.

#### Acceptance Criteria

1. THE Extractor SHALL write all generated Milestone_Documents to the `01-requirements/` directory using UTF-8 encoding without BOM
2. WHEN the `01-requirements/` directory does not exist, THE Extractor SHALL create it before writing files
3. WHEN a Milestone_Document with the same filename already exists, THE Extractor SHALL overwrite the existing file with the newly generated content
4. WHEN all Milestone_Documents are generated, THE Extractor SHALL generate or update a `README.md` index file in `01-requirements/` as defined by the README Index requirement (Requirement 9)
5. IF a file write operation fails due to filesystem errors (permission denied, disk full, or I/O error), THEN THE Extractor SHALL report a descriptive error identifying the target file path and the failure reason, and SHALL not leave a partially-written file in the directory
6. WHEN the Extractor completes writing all Milestone_Documents, THE Extractor SHALL remove any previously generated milestone files in `01-requirements/` whose filenames do not match the current set of generated Milestone_Documents

---

### Requirement 9: Generate README Index

**User Story:** As a developer, I want the Extractor to produce a README index file, so that the requirements directory has a navigable table of contents.

#### Acceptance Criteria

1. THE Extractor SHALL generate a `README.md` file in `01-requirements/` containing the project name and goal extracted from the Context_Document, and a source reference displaying the Documentation_name field from the Context_Document
2. THE Extractor SHALL include a Document Index table with columns: #, Document (linked), Milestone, Duration, Scope — containing exactly one row per generated Milestone_Document, ordered by milestone number ascending, where the Document column contains a relative markdown link to the milestone file
3. THE Extractor SHALL include an Epic Overview table with columns: Epic number, Name, Primary Milestone(s) — containing one row per unique Epic encountered across all milestones, ordered by Epic number ascending
4. THE Extractor SHALL include a Conventions section containing a description of the Story_ID `Epic.Feature.Story` numbering format, the Mobile_Marker symbols (`📱 Y` / `📱 N`) and their meaning, and the Business Rules bullet-point list format
5. IF no Milestone_Documents are generated, THEN THE Extractor SHALL produce the README.md with the project name, goal, and source reference, and display empty Document Index and Epic Overview tables (header row only, no data rows)

---

### Requirement 10: Pretty-Print Milestone Documents

**User Story:** As a developer, I want the Extractor to produce well-formatted markdown output, so that generated documents are readable and consistent.

#### Acceptance Criteria

1. THE Extractor SHALL format all output markdown with consistent heading levels: H1 for the Milestone_Document title, H2 for Feature group sections, H3 for individual Story sections
2. THE Extractor SHALL use exactly one blank line between each section element (headings, blockquotes, paragraphs, lists) and one horizontal rule (`---`) preceded and followed by a blank line between story blocks
3. THE Extractor SHALL wrap blockquote metadata (Duration, Epic, Scope) in `>` prefix notation immediately below the H1 heading, with each metadata field on its own `>` prefixed line
4. THE Extractor SHALL format Business Rules as unordered list items using `-` prefix with one space after the dash
5. THE Extractor SHALL format the User Story label as bold text (`**User Story:**`) followed by the story text on the same line
6. THE Extractor SHALL format the Business Rules heading as bold text (`**Business Rules & Logic:**`) on its own line followed by a blank line before the bullet list

---

### Requirement 11: Round-Trip Consistency

**User Story:** As a developer, I want the Extractor's output to be deterministic and idempotent, so that running the extraction multiple times on the same input produces identical output.

#### Acceptance Criteria

1. THE Extractor SHALL produce byte-identical Milestone_Documents when invoked multiple times with the same Source_Data input files (idempotency property)
2. THE Extractor SHALL produce deterministic output given identical input — no randomness, timestamps, or execution-dependent content SHALL appear in the document body
3. THE Extractor SHALL order all output elements (milestones, epics, features, stories) according to their source CSV row order, never based on hash maps, file system enumeration order, or other non-deterministic orderings
