#!/usr/bin/env python3
"""Validate a Git knowledge repository and render its provenance indexes."""

import argparse
from collections import defaultdict
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
from urllib.parse import quote


SLUG = re.compile(r"[a-z0-9]+(?:_[a-z0-9]+)*")
METADATA = re.compile(r"(Product|Service|Topic|Scope): (\S.*)")
GENERATED = "<!-- Generated from glossary/catalog.json -->\n"
ROOT_INDEX = "glossary/index.md"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def required_text(record, key):
    value = record.get(key)
    require(isinstance(value, str) and value.strip(), f"Missing or invalid {key}: {record!r}")
    return value


def required_list(record, key):
    value = record.get(key)
    require(isinstance(value, list), f"Expected a list for {key}")
    return value


def files_under(root, directory):
    start = root / directory
    require(start.is_dir() and not start.is_symlink(), f"Missing or unsafe directory: {directory}")
    files = set()
    for path in start.rglob("*"):
        require(not path.is_symlink(), f"Symbolic link is not allowed: {path.relative_to(root)}")
        if not path.is_dir():
            require(path.is_file(), f"Expected a regular file: {path.relative_to(root)}")
            files.add(path.relative_to(root).as_posix())
    return files


def relative_path(value, directory):
    path = PurePosixPath(value)
    require(
        path.as_posix() == value and len(path.parts) > 1
        and path.parts[0] == directory and ".." not in path.parts,
        f"Expected a normalized path under {directory}: {value!r}",
    )
    return path


def compare_files(actual, expected, label):
    missing, extra = sorted(expected - actual), sorted(actual - expected)
    require(not (missing or extra), f"{label}: missing {missing}, unexpected {extra}")


def check_chunk(root, name, chunk_files):
    path = relative_path(name, "optimized_chunks")
    require(
        len(path.parts) >= 3 and path.suffix == ".md"
        and all(SLUG.fullmatch(part) for part in (*path.parts[1:-1], path.stem)),
        f"Invalid chunk name or topic path: {name}",
    )
    require(name in chunk_files, f"Missing chunk: {name}")
    content = (root / name).read_bytes().decode("utf-8")
    require(len(content) <= 300, f"{name}: {len(content)} characters exceeds 300")
    require("\r" not in content and "\x00" not in content, f"Invalid text encoding or line endings: {name}")
    header, separator, body = content.partition("\n\n")
    require(separator and body.strip(), f"Missing blank line or chunk body: {name}")
    fields = set()
    for line in header.split("\n"):
        match = METADATA.fullmatch(line)
        require(match and match[1] not in fields, f"Invalid or repeated metadata in {name}: {line!r}")
        fields.add(match[1])
    require(fields & {"Product", "Service", "Topic"}, f"Missing product, service, or topic in {name}")
    return len(content)


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def audit(root, catalog):
    originals = files_under(root, "original_docs")
    chunk_files = files_under(root, "optimized_chunks")
    sources, units, chunks = {}, {}, set()
    for source in required_list(catalog, "sources"):
        name = required_text(source, "path")
        relative_path(name, "original_docs")
        require(name in originals, f"Missing original source: {name}")
        require(name not in sources, f"Repeated source: {name}")
        require(sha256_file(root / name) == required_text(source, "sha256"), f"Original SHA-256 mismatch: {name}")
        source_units = required_list(source, "units")
        require(source_units, f"Missing inventory for {name}")
        sources[name] = []
        locators = set()
        for unit in source_units:
            unit_id = required_text(unit, "id")
            require(SLUG.fullmatch(unit_id) and unit_id not in units, f"Invalid or repeated unit ID: {unit_id}")
            locator = required_text(unit, "locator")
            require(locator not in locators, f"Repeated source locator in {name}: {locator}")
            locators.add(locator)
            required_text(unit, "title")
            mode = required_text(unit, "mode")
            require(mode in {"verbatim", "reformulated", "withheld"}, f"Invalid mode for {unit_id}: {mode}")
            if mode != "verbatim":
                required_text(unit, "note")
            unit = {**unit, "source": name}
            if mode == "withheld":
                require("chunk" not in unit, f"Withheld unit must have no upload file: {unit_id}")
            else:
                chunk = required_text(unit, "chunk")
                require(chunk not in chunks, f"Chunk assigned to multiple units: {chunk}")
                chunk_length = check_chunk(root, chunk, chunk_files)
                unit["characters"] = chunk_length
                chunks.add(chunk)
            units[unit_id] = unit
            sources[name].append(unit)

    compare_files(originals, set(sources), "Original sources")
    compare_files(chunk_files, chunks, "Upload chunks")
    findings = required_list(catalog, "findings")
    for finding in findings:
        kind = required_text(finding, "kind")
        require(kind in {"conflict", "collision", "ambiguity"}, f"Invalid finding kind: {kind}")
        ids = required_list(finding, "units")
        require(all(isinstance(key, str) and key in units for key in ids), f"Unknown finding unit ID: {ids}")
        require(len(set(ids)) == len(ids) and len(ids) >= (1 if kind == "ambiguity" else 2),
                f"Invalid finding unit count: {ids}")
        required_text(finding, "detail")
    return sources, units, findings


def plain(value):
    return re.sub(r"([\\`*\[\]<>_!~&])", r"\\\1", " ".join(value.split()))


def link(label, target, index):
    location = os.path.relpath(target, start=PurePosixPath(index).parent)
    return f"[{plain(label)}]({quote(location)})"


def unit_row(unit, index):
    title = plain(unit["title"])
    if "chunk" in unit:
        title = link(unit["title"], unit["chunk"], index)
    metrics = f", {unit['characters']} chars" if "characters" in unit else ""
    note = f". {plain(unit['note'])}" if "note" in unit else ""
    source = link(unit["source"], unit["source"], index)
    return f"- {title} (`{unit['id']}`, {unit['mode']}{metrics}) · {source} · {plain(unit['locator'])}{note}"


def render_indexes(sources, units, findings):
    topic_entries = defaultdict(list)
    for unit in units.values():
        if "chunk" in unit:
            topic = PurePosixPath(unit["chunk"]).parent.relative_to("optimized_chunks")
            topic_entries[topic].append(unit)
            for parent in topic.parents:
                if parent.parts:
                    topic_entries.setdefault(parent, [])

    lines = ["# Knowledge index", "", "Edit [catalog.json](catalog.json) and regenerate these indexes."]
    lines.extend(["", "## Topics", ""])
    for topic in sorted(topic_entries):
        lines.append(f"- {link(topic.as_posix(), f'glossary/{topic}/index.md', ROOT_INDEX)}")
    lines.extend(["", "## Sources and units", ""])
    for source, entries in sorted(sources.items()):
        lines.extend([f"### {link(source, source, ROOT_INDEX)}", ""])
        lines.extend(unit_row(unit, ROOT_INDEX) for unit in entries)
        lines.append("")
    lines.extend(["## Withheld units", ""])
    withheld = [unit_row(unit, ROOT_INDEX) for unit in units.values() if unit["mode"] == "withheld"]
    lines.extend(withheld or ["None recorded."])
    lines.extend(["", "## Retrieval findings", ""])
    if not findings:
        lines.append("None recorded.")
    for finding in findings:
        lines.append(f"- **{finding['kind'].capitalize()}** · {plain(finding['detail'])}")
        lines.extend(f"  {unit_row(units[key], ROOT_INDEX)}" for key in finding["units"])

    indexes = {ROOT_INDEX: GENERATED + "\n".join(lines) + "\n"}
    for topic, entries in sorted(topic_entries.items()):
        index = f"glossary/{topic}/index.md"
        lines = [f"# {plain(topic.as_posix())}", "", link("Knowledge index", ROOT_INDEX, index), ""]
        lines.extend(f"- {link(child.name, f'glossary/{child}/index.md', index)}"
                     for child in sorted(topic_entries) if child.parent == topic)
        lines.extend(unit_row(unit, index) for unit in sorted(entries, key=lambda unit: unit["chunk"]))
        indexes[index] = GENERATED + "\n".join(lines).rstrip() + "\n"
    return indexes


def sync_indexes(root, actual, expected, render):
    actual = {path for path in actual if PurePosixPath(path).name == "index.md"}
    if not render:
        compare_files(actual, set(expected), "Glossary indexes")
        for path, content in expected.items():
            require((root / path).read_bytes() == content.encode("utf-8"), f"Stale index: {path}")
        return

    for path in actual:
        require((root / path).read_bytes().startswith(GENERATED.encode()), f"Refusing to overwrite manual index: {path}")
    for path, content in expected.items():
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content.encode("utf-8"))
    for path in sorted(actual - set(expected)):
        (root / path).unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo_root", type=Path)
    parser.add_argument("--render", action="store_true", help="Generate glossary indexes after validation")
    args = parser.parse_args()
    root = args.repo_root.resolve()
    try:
        git_root = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=root, check=True,
                                  capture_output=True, text=True).stdout.rstrip("\n")
        require(Path(git_root).resolve() == root, "Pass the root of the knowledge Git repository")
        glossary = files_under(root, "glossary")
        catalog = json.loads((root / "glossary/catalog.json").read_bytes())
        sources, units, findings = audit(root, catalog)
        sync_indexes(root, glossary, render_indexes(sources, units, findings), args.render)
    except (OSError, ValueError, AttributeError, subprocess.CalledProcessError) as error:
        print(f"Audit failed: {error}", file=sys.stderr)
        return 1

    counts = {mode: sum(unit["mode"] == mode for unit in units.values())
              for mode in ("verbatim", "reformulated", "withheld")}
    summary = ", ".join(f"{count} {mode}" for mode, count in counts.items())
    print(f"Validated {len(sources)} sources, {summary}, {len(findings)} retrieval findings")
    return 0


if __name__ == "__main__":
    sys.exit(main())
