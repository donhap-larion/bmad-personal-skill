"""CLI command handler for the extract-requirements pipeline.

Orchestrates the full pipeline: discover → read → parse → group →
transform → render → write. Outputs JSON result on success or failure.
"""

from __future__ import annotations

import glob
import os
from pathlib import Path

from ..core.common import ensure_dir, print_json, write_atomic
from ..extract.context_parser import ContextParseError, parse_context
from ..extract.csv_parser import parse_feature_csv
from ..extract.markdown_renderer import render_milestone_doc
from ..extract.milestone_grouper import group_by_milestone
from ..extract.models import ProjectContext
from ..extract.readme_generator import render_readme
from ..extract.source_reader import (
    EncodingError,
    InputDirNotFoundError,
    NoCsvFilesError,
    discover_sources,
    read_source_file,
)
from ..extract.story_transformer import transform_milestone


def cmd_extract_requirements(args: list[str]) -> int:
    """CLI entry point for extract-requirements command.

    Args:
        args: Command-line arguments (after the command name).
              Supports --input-dir PATH and --output-dir PATH.

    Returns:
        0 on success, 1 on fatal error.
    """
    input_dir = Path(_arg_value(args, "--input-dir") or "00-data/")
    output_dir = Path(_arg_value(args, "--output-dir") or "01-requirements/")

    warnings: list[dict[str, str]] = []

    # --- Discover sources ---
    try:
        sources = discover_sources(input_dir)
    except InputDirNotFoundError as exc:
        print_json({"ok": False, "error": exc.error_type, "detail": exc.detail})
        return 1
    except NoCsvFilesError as exc:
        print_json({"ok": False, "error": exc.error_type, "detail": exc.detail})
        return 1

    # --- Read CSV files ---
    csv_contents: list[str] = []
    for csv_path in sources.csv_files:
        try:
            content = read_source_file(csv_path)
            csv_contents.append(content)
        except EncodingError as exc:
            warnings.append({
                "type": exc.error_type,
                "location": str(exc.path),
                "message": exc.detail,
            })

    # If all CSV files had encoding errors, treat as fatal
    if not csv_contents:
        print_json({
            "ok": False,
            "error": "no_readable_csv",
            "detail": "All CSV files had encoding errors",
        })
        return 1

    # --- Read context files ---
    context = ProjectContext(project_name="", documentation_name="", goal="")
    for ctx_path in sources.context_files:
        try:
            ctx_content = read_source_file(ctx_path)
        except EncodingError as exc:
            warnings.append({
                "type": exc.error_type,
                "location": str(exc.path),
                "message": exc.detail,
            })
            continue
        try:
            context = parse_context(ctx_content)
            break  # Use first successfully parsed context
        except ContextParseError as exc:
            warnings.append({
                "type": exc.error_type,
                "location": str(ctx_path),
                "message": exc.detail,
            })

    # --- Parse CSV content ---
    all_records = []
    for content in csv_contents:
        records = parse_feature_csv(content)
        all_records.extend(records)

    # --- Group by milestone ---
    groups = group_by_milestone(all_records)

    # --- Transform each group ---
    milestone_docs = []
    for group in groups:
        doc = transform_milestone(group, context)
        milestone_docs.append(doc)

    # --- Render milestone documents ---
    rendered_files: dict[str, str] = {}
    for doc in milestone_docs:
        filename = f"milestone-{doc.header.number}-{doc.slug}.md"
        rendered_files[filename] = render_milestone_doc(doc)

    # --- Render README ---
    readme_content = render_readme(milestone_docs, context)
    rendered_files["README.md"] = readme_content

    # --- Write output files ---
    ensure_dir(output_dir)

    written_files: list[str] = []
    try:
        for filename, content in rendered_files.items():
            target_path = output_dir / filename
            write_atomic(target_path, content)
            written_files.append(filename)
    except OSError as exc:
        print_json({
            "ok": False,
            "error": "write_error",
            "detail": f"Failed to write {filename}: {exc}",
        })
        return 1

    # --- Remove stale milestone files ---
    milestone_pattern = str(output_dir / "milestone-*.md")
    existing_milestone_files = glob.glob(milestone_pattern)
    current_milestone_filenames = {
        f for f in rendered_files if f.startswith("milestone-")
    }
    for existing_path in existing_milestone_files:
        existing_name = os.path.basename(existing_path)
        if existing_name not in current_milestone_filenames:
            try:
                os.remove(existing_path)
            except OSError:
                pass  # Best-effort cleanup

    # --- Output JSON result ---
    result: dict = {
        "ok": True,
        "files": written_files,
        "milestones": len(milestone_docs),
    }
    if warnings:
        result["warnings"] = warnings

    print_json(result)
    return 0


def _arg_value(args: list[str], flag: str) -> str:
    """Extract a flag value from the argument list.

    Looks for `flag` followed by its value in the next position.
    Returns empty string if not found.
    """
    for index, value in enumerate(args):
        if value == flag and index + 1 < len(args):
            return args[index + 1]
    return ""
