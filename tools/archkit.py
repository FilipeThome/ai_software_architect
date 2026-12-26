#!/usr/bin/env python3
"""archkit: scaffold, check, connect, and validate architecture packages.

Standard library only, so every host and CI runner can run it with Python 3.10+.

    python tools/archkit.py new <slug> --title "<title>" [--requirements FILE] [--root DIR]
    python tools/archkit.py adr <slug-or-path> "<title>" [--root DIR]
    python tools/archkit.py check <package-path> [--final]
    python tools/archkit.py connect <name>... [--scope user|project|local] [--dry-run] | --list
    python tools/archkit.py validate
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / ".agents" / "skills" / "architect-workflow" / "templates"
CONNECTORS = ROOT / "mcp" / "connectors.json"
FIXTURE = ROOT / "tests" / "fixtures" / "sample-package"

PLACEHOLDER = "TODO(architect)"
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ADR_NAME = re.compile(r"^(\d{4})-[a-z0-9]+(?:-[a-z0-9]+)*\.md$")
ADR_STATUS = re.compile(r"^(proposed|accepted|deprecated|rejected|superseded by \d{4})$")
DECISION_KEYS = (
    "Decision", "Requirements", "Forces", "Style", "Patterns", "Rejected", "Domain", "Data",
    "Integration", "Deployment", "Twelve-factor", "Compliance", "Security", "Fitness", "Risks", "Diagrams", "ADRs",
)
DECISION_VALUES = {"proposed", "approved", "changes required"}
VERDICTS = {"accept", "changes required"}
MAX_FORCES = 3
MERMAID_KINDS = {
    "C4Context", "C4Container", "C4Component", "C4Dynamic", "C4Deployment", "flowchart", "graph",
    "sequenceDiagram", "stateDiagram", "stateDiagram-v2", "erDiagram", "classDiagram",
    "architecture-beta", "block-beta", "journey", "timeline", "mindmap",
}
REQUIRED_PACKAGE_FILES = (
    "requirements.source.md", "requirements.md", "domain.md", "decision.md", "threat-model.md",
    "guidelines.md", "arc42.md", "review.md", "diagrams/context.mmd", "diagrams/container.mmd",
)
GUIDELINE_SECTIONS = (
    "## Containers", "## Principles", "## Patterns", "## Clean code", "## Twelve-factor", "## Testing",
    "## Security", "## Delivery", "## Definition of done", "## Agent contract",
)
SKILLS = ROOT / ".agents" / "skills"
CATALOG_ID = re.compile(r"(?:\*\*|^#+\s+|^\|\s*)`?([A-Z]{2,4}-[A-Z0-9]+(?:-[A-Z0-9]+)*)`?(?=[\s*|:`])", re.MULTILINE)
CITED_ID = re.compile(r"(?<![A-Za-z0-9-])([A-Z]{2,4}-[A-Z0-9]+(?:-[A-Z0-9]+)*)(?![A-Za-z0-9-]|\.\d)")
ADR_SECTIONS = ("## Context", "## Decision", "## Consequences")
TEMPLATE_ONLY = {"adr.md"}


class ArchError(Exception):
    """A user-facing error: printed without a traceback."""


# ---------- helpers ----------

def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def render(text: str, values: dict[str, str]) -> str:
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def kebab(text: str) -> str:
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-")
    if not slug:
        raise ArchError(f"cannot build a file name from {text!r}")
    return slug


def today() -> str:
    return dt.date.today().isoformat()


def resolve_package(ref: str, root: Path) -> Path:
    candidate = Path(ref)
    if candidate.is_dir():
        return candidate
    package = root / "architecture" / ref
    if not package.is_dir():
        raise ArchError(f"package not found: {ref} (looked in {package})")
    return package


def key_values(text: str) -> dict[str, str]:
    """First `Key: value` per key, from any line. Table rows and headings are ignored."""
    values: dict[str, str] = {}
    for line in text.splitlines():
        match = re.match(r"^([A-Z][A-Za-z0-9-]*):\s*(.*)$", line.strip())
        if match and match.group(1) not in values:
            values[match.group(1)] = match.group(2).strip()
    return values


def table_rows(text: str, first_cell: str) -> list[list[str]]:
    rows = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("|"):
            cells = [cell.strip() for cell in stripped.strip("|").split("|")]
            if cells and cells[0].startswith(first_cell):
                rows.append(cells)
    return rows


def items(value: str) -> list[str]:
    return [item.strip() for item in value.split(";") if item.strip()]


def front_matter(text: str) -> dict[str, str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    data: dict[str, str] = {}
    key = None
    for line in lines[1:]:
        if line.strip() == "---":
            return data
        match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if match:
            key, value = match.group(1), match.group(2).strip()
            data[key] = "" if value in {">", "|", ">-", "|-"} else value.strip("\"'")
        elif key and line.startswith((" ", "\t")):
            data[key] = (data[key] + " " + line.strip()).strip()
    return {}


# ---------- new / adr ----------

def scaffold(slug: str, title: str, root: Path, requirements: Path | None) -> Path:
    if not SLUG.match(slug):
        raise ArchError(f"slug must be kebab-case ascii: {slug!r}")
    dest = root / "architecture" / slug
    if dest.exists():
        raise ArchError(f"{dest} already exists; pick another slug or edit it in place")
    values = {"title": title, "slug": slug, "date": today()}
    for src in sorted(TEMPLATES.rglob("*")):
        rel = src.relative_to(TEMPLATES)
        if src.is_file() and rel.as_posix() not in TEMPLATE_ONLY:
            write(dest / rel, render(read(src), values))
    if requirements is not None:
        if not requirements.is_file():
            raise ArchError(f"requirements file not found: {requirements}")
        source = read(requirements)
    else:
        source = f"# Requirements source: {title}\n\n{PLACEHOLDER}: paste the product requirements here, unchanged.\n"
    write(dest / "requirements.source.md", source)
    return dest


def new_adr(package: Path, title: str) -> Path:
    adr_dir = package / "adr"
    adr_dir.mkdir(exist_ok=True)
    numbers = [int(m.group(1)) for f in adr_dir.iterdir() if (m := ADR_NAME.match(f.name))]
    number = f"{max(numbers, default=0) + 1:04d}"
    path = adr_dir / f"{number}-{kebab(title)}.md"
    values = {"number": number, "adr_title": title, "date": today()}
    write(path, render(read(TEMPLATES / "adr.md"), values))
    return path


# ---------- check ----------

def check_package(package: Path, final: bool = False) -> list[str]:
    errors: list[str] = []
    if not package.is_dir():
        return [f"{package}: not a directory"]

    for rel in REQUIRED_PACKAGE_FILES:
        if not (package / rel).is_file():
            errors.append(f"{rel}: missing")

    for path in sorted(package.rglob("*")):
        if path.is_file() and path.suffix in {".md", ".mmd", ".dsl"}:
            for number, line in enumerate(read(path).splitlines(), 1):
                if PLACEHOLDER in line:
                    errors.append(f"{path.relative_to(package).as_posix()}:{number}: placeholder left")

    errors += check_decision(package, final)
    errors += check_adrs(package)
    errors += check_diagrams(package)
    errors += check_requirements(package)
    errors += check_threats(package, final)
    errors += check_review(package, final)
    errors += check_guidelines(package)

    arc42 = package / "arc42.md"
    if arc42.is_file() and "published" not in front_matter(read(arc42)):
        errors.append("arc42.md: front matter needs a `published:` key")
    return errors


def check_decision(package: Path, final: bool) -> list[str]:
    path = package / "decision.md"
    if not path.is_file():
        return []
    values = key_values(read(path))
    errors = [f"decision.md: `{key}:` line missing or empty" for key in DECISION_KEYS if not values.get(key)]
    decision = values.get("Decision", "").lower()
    if decision and decision not in DECISION_VALUES:
        errors.append(f"decision.md: Decision must be one of {sorted(DECISION_VALUES)}, got {decision!r}")
    forces = items(values.get("Forces", ""))
    if len(forces) > MAX_FORCES:
        errors.append(f"decision.md: {len(forces)} forces; rank at most {MAX_FORCES}")
    for key in ("Diagrams", "ADRs"):
        for ref in items(values.get(key, "")):
            if not ref.startswith("http") and not (package / ref).is_file():
                errors.append(f"decision.md: {key} lists {ref}, which does not exist")
    if final:
        if decision != "approved":
            errors.append("decision.md: final check needs `Decision: approved`")
        if values.get("Security", "").lower().startswith("pending"):
            errors.append("decision.md: final check needs the threat model result in `Security:`")
    return errors


def check_adrs(package: Path) -> list[str]:
    adr_dir = package / "adr"
    files = sorted(adr_dir.glob("*.md")) if adr_dir.is_dir() else []
    if not files:
        return ["adr/: needs at least one ADR"]
    errors, numbers = [], []
    for path in files:
        match = ADR_NAME.match(path.name)
        if not match:
            errors.append(f"adr/{path.name}: name must be NNNN-kebab-title.md")
            continue
        numbers.append(int(match.group(1)))
        text = read(path)
        status = key_values(text).get("Status", "").lower()
        if not ADR_STATUS.match(status):
            errors.append(f"adr/{path.name}: Status must be proposed, accepted, deprecated, rejected, or superseded by NNNN")
        for heading in ADR_SECTIONS:
            if not re.search(rf"^{re.escape(heading)}\s*$", text, re.MULTILINE):
                errors.append(f"adr/{path.name}: missing `{heading}`")
    if numbers and sorted(numbers) != list(range(1, len(numbers) + 1)):
        errors.append(f"adr/: numbers must run 0001..{len(numbers):04d} without gaps or duplicates")
    return errors


def check_diagrams(package: Path) -> list[str]:
    errors = []
    for path in sorted((package / "diagrams").glob("*.mmd")) if (package / "diagrams").is_dir() else []:
        lines = [l.strip() for l in read(path).splitlines() if l.strip() and not l.strip().startswith("%%")]
        kind = lines[0].split()[0] if lines else ""
        if kind not in MERMAID_KINDS:
            errors.append(f"diagrams/{path.name}: first line must be a Mermaid diagram type, got {kind!r}")
        if kind.startswith("C4") and not any(l.startswith("title ") for l in lines):
            errors.append(f"diagrams/{path.name}: C4 diagram needs a title")
    dsl = package / "diagrams" / "workspace.dsl"
    if dsl.is_file():
        text = read(dsl)
        if not re.search(r"^\s*workspace\b", text, re.MULTILINE) or "views" not in text:
            errors.append("diagrams/workspace.dsl: needs a workspace with model and views")
    return errors


def check_requirements(package: Path) -> list[str]:
    path = package / "requirements.md"
    if path.is_file() and not table_rows(read(path), "QA-"):
        return ["requirements.md: needs at least one quality-attribute scenario row (QA-n)"]
    return []


def check_threats(package: Path, final: bool) -> list[str]:
    path = package / "threat-model.md"
    if not path.is_file():
        return []
    rows = table_rows(read(path), "T-")
    if not rows:
        return ["threat-model.md: needs at least one threat row (T-n)"]
    errors = []
    for cells in rows:
        if len(cells) < 7:
            errors.append(f"threat-model.md: {cells[0]} needs 7 columns")
            continue
        severity, status = cells[4].lower(), cells[6].lower()
        if final and severity in {"critical", "high"} and status == "open":
            errors.append(f"threat-model.md: {cells[0]} is {severity} and still open")
    return errors


def catalog_ids() -> set[str]:
    """IDs defined in the skill catalogs: a bold, heading, or first-cell ID such as **DES-SRP Single responsibility**."""
    ids: set[str] = set()
    for path in SKILLS.rglob("*.md"):
        if TEMPLATES not in path.parents:
            ids.update(CATALOG_ID.findall(read(path)))
    return ids


def resolves(cited: str, known: set[str]) -> bool:
    """An ID resolves when a catalog defines it, or when it names a family such as SCD-AUTHN for SCD-AUTHN-1."""
    return cited in known or any(k.startswith(cited + "-") for k in known)


def unresolved_ids(text: str, known: set[str]) -> tuple[set[str], set[str]]:
    """Return (cited catalog IDs, the ones that do not resolve). Only prefixes a catalog uses count as IDs."""
    prefixes = {i.split("-", 1)[0] for i in known}
    cited = {i for i in CITED_ID.findall(text) if i.split("-", 1)[0] in prefixes}
    return cited, {i for i in cited if not resolves(i, known)}


def check_guidelines(package: Path) -> list[str]:
    path = package / "guidelines.md"
    if not path.is_file():
        return []
    text = read(path)
    errors = [f"guidelines.md: missing `{h}`" for h in GUIDELINE_SECTIONS
              if not re.search(rf"^{re.escape(h)}\s*$", text, re.MULTILINE)]
    cited, unknown = unresolved_ids(text, catalog_ids())
    for name in sorted(unknown):
        errors.append(f"guidelines.md: {name} is not defined in any catalog under .agents/skills")
    if not cited - unknown:
        errors.append("guidelines.md: cites no catalog ID")
    return errors


def check_review(package: Path, final: bool) -> list[str]:
    path = package / "review.md"
    if not path.is_file():
        return []
    verdict = key_values(read(path)).get("Verdict", "").lower()
    if verdict not in VERDICTS:
        return [f"review.md: Verdict must be one of {sorted(VERDICTS)}"]
    if final and verdict != "accept":
        return ["review.md: final check needs `Verdict: accept`"]
    return []


# ---------- connect ----------

def load_connectors() -> dict[str, dict]:
    return json.loads(read(CONNECTORS))["connectors"]


def connect_command(name: str, spec: dict, scope: str, env: dict[str, str]) -> list[str]:
    cmd = ["claude", "mcp", "add", "--scope", scope]
    if spec["transport"] == "stdio":
        return cmd + [name, "--", spec["command"], *spec["args"]]
    cmd += ["--transport", spec["transport"]]
    env_name = spec.get("client_id_env")
    if env_name:
        client_id = env.get(env_name, "").strip()
        if not client_id:
            raise ArchError(f"{name}: set {env_name} to your OAuth client ID first ({spec.get('docs', '')})")
        cmd += ["--client-id", client_id, "--client-secret"]
        if spec.get("callback_port"):
            cmd += ["--callback-port", str(spec["callback_port"])]
    return cmd + [name, spec["url"]]


def cmd_connect(args: argparse.Namespace) -> int:
    connectors = load_connectors()
    if args.list or not args.names:
        for name, spec in connectors.items():
            mark = "*" if spec.get("default") else " "
            print(f"{mark} {name:<15} {spec['category']:<10} {spec['transport']:<6} {spec['purpose']}")
        print("* = in .mcp.json by default. OAuth servers ask you to sign in on first use (/mcp).")
        return 0
    unknown = [n for n in args.names if n not in connectors]
    if unknown:
        raise ArchError(f"unknown connector(s): {', '.join(unknown)}; run `connect --list`")
    commands = [connect_command(n, connectors[n], args.scope, dict(os.environ)) for n in args.names]
    claude = shutil.which("claude")
    failed = 0
    for cmd in commands:
        print(subprocess.list2cmdline(cmd))
        if args.dry_run:
            continue
        if claude is None:
            raise ArchError("claude CLI not on PATH; run the printed commands in your host instead")
        failed += subprocess.run([claude, *cmd[1:]], check=False).returncode != 0
    return 1 if failed else 0


# ---------- validate (the framework itself) ----------

REQUIRED_REPO_FILES = (
    "AGENTS.md", "CLAUDE.md", "README.md", "README.pt-BR.md", "docs/architecture.md", ".gitignore", ".gitattributes",
    ".env.example", ".mcp.json", ".cursor/mcp.json", ".vscode/mcp.json", ".gemini/settings.json",
    ".cursor/rules/architect.mdc", ".github/copilot-instructions.md", ".github/workflows/validate.yml",
    "mcp/connectors.json", "memory/memory.md", "memory/context.md", "memory/error_patterns.md",
    "memory/cache.md", ".claude/commands/architect.md", ".claude/commands/guidelines.md",
    ".claude/agents/guidelines-writer.md", "tests/test_archkit.py",
)
LINK = re.compile(r"\]\(([^)\s]+)\)")
SKILL_REF = re.compile(r"\.agents/skills/([a-z0-9-]+)((?:/[A-Za-z0-9_.-]+)*)")


SKIP_DIRS = {".git", "node_modules", "architecture"}


def markdown_files() -> list[Path]:
    skip = SKIP_DIRS
    files = []
    for path in ROOT.rglob("*"):
        rel = path.relative_to(ROOT)
        if path.is_file() and path.suffix in {".md", ".mdc"} and not skip.intersection(rel.parts):
            files.append(path)
    return files


def prose_lines(text: str):
    fenced = False
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif not fenced:
            yield number, line


def validate_links() -> list[str]:
    errors = []
    for path in markdown_files():
        rel = path.relative_to(ROOT).as_posix()
        in_template = TEMPLATES in path.parents or FIXTURE in path.parents
        text = read(path)
        for match in SKILL_REF.finditer(text):
            target = ROOT / ".agents" / "skills" / match.group(1) / match.group(2).lstrip("/")
            if not target.exists():
                errors.append(f"{rel}: reference to missing {match.group(0)}")
        if in_template:
            continue
        for number, line in prose_lines(text):
            for link in LINK.findall(line):
                target = link.split("#", 1)[0]
                if not target or re.match(r"^[a-z]+:", target):
                    continue
                if not (path.parent / target).exists():
                    errors.append(f"{rel}:{number}: broken link {link}")
    return errors


def validate_skills() -> list[str]:
    errors = []
    skill_dirs = sorted(p for p in (ROOT / ".agents" / "skills").iterdir() if p.is_dir())
    for skill in skill_dirs:
        path = skill / "SKILL.md"
        if not path.is_file():
            errors.append(f".agents/skills/{skill.name}: missing SKILL.md")
            continue
        meta = front_matter(read(path))
        if meta.get("name") != skill.name:
            errors.append(f".agents/skills/{skill.name}/SKILL.md: name must be {skill.name!r}")
        if len(meta.get("description", "")) < 40:
            errors.append(f".agents/skills/{skill.name}/SKILL.md: description missing or too short")
    listed = set(re.findall(r"^\|\s*`([a-z0-9-]+)`\s*\|", read(ROOT / "CLAUDE.md"), re.MULTILINE))
    present = {p.name for p in skill_dirs}
    agents = {p.stem for p in (ROOT / ".claude" / "agents").glob("*.md")}
    for name in sorted(present - listed):
        errors.append(f"CLAUDE.md: skill {name} is not in the index")
    for name in sorted(listed - present - agents):
        errors.append(f"CLAUDE.md: lists {name}, which is neither a skill nor an agent")
    return errors


def validate_agents() -> list[str]:
    errors = []
    agents = sorted((ROOT / ".claude" / "agents").glob("*.md"))
    if not agents:
        errors.append(".claude/agents: no agents")
    for path in agents:
        meta = front_matter(read(path))
        if meta.get("name") != path.stem:
            errors.append(f".claude/agents/{path.name}: name must be {path.stem!r}")
        if len(meta.get("description", "")) < 40:
            errors.append(f".claude/agents/{path.name}: description missing or too short")
    for path in sorted((ROOT / ".claude" / "commands").glob("*.md")):
        if not front_matter(read(path)).get("description"):
            errors.append(f".claude/commands/{path.name}: needs a description")
    return errors


def validate_mcp() -> list[str]:
    errors = []
    parsed = {}
    for rel in (".mcp.json", ".cursor/mcp.json", ".vscode/mcp.json", "mcp/connectors.json", ".gemini/settings.json"):
        try:
            parsed[rel] = json.loads(read(ROOT / rel))
        except (OSError, ValueError) as exc:
            errors.append(f"{rel}: {exc}")
    if errors:
        return errors
    defaults = {n: s for n, s in parsed["mcp/connectors.json"]["connectors"].items() if s.get("default")}
    hosts = {
        ".mcp.json": parsed[".mcp.json"].get("mcpServers", {}),
        ".cursor/mcp.json": parsed[".cursor/mcp.json"].get("mcpServers", {}),
        ".vscode/mcp.json": parsed[".vscode/mcp.json"].get("servers", {}),
    }
    for rel, servers in hosts.items():
        if set(servers) != set(defaults):
            errors.append(f"{rel}: servers {sorted(servers)} differ from default connectors {sorted(defaults)}")
            continue
        for name, spec in defaults.items():
            entry = servers[name]
            if spec["transport"] == "stdio":
                if entry.get("command") != spec["command"] or entry.get("args") != spec["args"]:
                    errors.append(f"{rel}: {name} command differs from mcp/connectors.json")
            elif entry.get("url") != spec["url"]:
                errors.append(f"{rel}: {name} url differs from mcp/connectors.json")
    if parsed[".gemini/settings.json"].get("context", {}).get("fileName") != "AGENTS.md":
        errors.append(".gemini/settings.json: context.fileName must be AGENTS.md")
    return errors


def validate_templates() -> list[str]:
    errors = []
    with tempfile.TemporaryDirectory() as tmp:
        package = scaffold("smoke-test", "Smoke test", Path(tmp), None)
        result = check_package(package)
        if not any("placeholder left" in e for e in result):
            errors.append("templates: a fresh scaffold must fail check on placeholders")
        structural = [e for e in result if "placeholder" not in e and "TODO" not in e]
        expected = ("Verdict", "QA-", "T-n", "cites no catalog ID")
        unexpected = [e for e in structural if not any(x in e for x in expected)]
        errors += [f"templates: {e}" for e in unexpected]
    errors += [f"fixture: {e}" for e in check_package(FIXTURE, final=True)]
    return errors


def validate_catalog_refs() -> list[str]:
    """Every catalog ID a skill cites must be defined somewhere, so guidelines never inherit a dangling rule."""
    known = catalog_ids()
    errors = []
    for path in sorted(SKILLS.rglob("*.md")):
        if TEMPLATES in path.parents:
            continue
        _, unknown = unresolved_ids(read(path), known)
        errors += [f"{path.relative_to(ROOT).as_posix()}: cites {name}, which no catalog defines" for name in sorted(unknown)]
    return errors


DASHES = {"\u2014": "em dash", "\u2013": "en dash"}
SPACED_HYPHEN = re.compile(r"[A-Za-z)*] - [A-Za-z(*]")
WRITING_SUFFIXES = {".mmd", ".dsl"}


def writing_errors(text: str, name: str, prose: bool = True) -> list[str]:
    """Dash punctuation in one file. Dashes fail everywhere; a spaced hyphen fails only in prose outside code."""
    errors, fenced = [], False
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        found = [label for mark, label in DASHES.items() if mark in line]
        if prose and not fenced and SPACED_HYPHEN.search(re.sub(r"`[^`]*`", "x", line)):
            found.append("spaced hyphen")
        errors += [f"{name}:{number}: {label} used as punctuation; see Writing in AGENTS.md" for label in found]
    return errors


def validate_writing() -> list[str]:
    errors = []
    for path in markdown_files():
        errors += writing_errors(read(path), path.relative_to(ROOT).as_posix())
    others = [p for p in ROOT.rglob("*") if p.is_file() and p.suffix in WRITING_SUFFIXES
              and not SKIP_DIRS.intersection(p.relative_to(ROOT).parts)]
    for path in others + [ROOT / "tools" / "archkit.py", ROOT / "tests" / "test_archkit.py"]:
        errors += writing_errors(read(path), path.relative_to(ROOT).as_posix(), prose=False)
    return errors


def validate() -> list[str]:
    errors = [f"{rel}: missing" for rel in REQUIRED_REPO_FILES if not (ROOT / rel).is_file()]
    for check in (validate_skills, validate_agents, validate_mcp, validate_links, validate_catalog_refs,
                  validate_templates, validate_writing):
        errors += check()
    return errors


# ---------- cli ----------

def report(errors: list[str], ok: str) -> int:
    for error in errors:
        print(f"FAIL {error}")
    print(f"{len(errors)} problem(s)" if errors else ok)
    return 1 if errors else 0


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="archkit", description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("new", help="scaffold architecture/<slug>/ from the templates")
    p.add_argument("slug")
    p.add_argument("--title", required=True)
    p.add_argument("--requirements", type=Path)
    p.add_argument("--root", type=Path, default=Path.cwd())

    p = sub.add_parser("adr", help="add the next numbered ADR to a package")
    p.add_argument("package")
    p.add_argument("title")
    p.add_argument("--root", type=Path, default=Path.cwd())

    p = sub.add_parser("check", help="check a package; --final also needs approval and an accept verdict")
    p.add_argument("package", type=Path)
    p.add_argument("--final", action="store_true")

    p = sub.add_parser("connect", help="add MCP connectors to Claude Code")
    p.add_argument("names", nargs="*")
    p.add_argument("--scope", choices=("user", "project", "local"), default="user")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--list", action="store_true")

    sub.add_parser("validate", help="validate this framework repository")

    args = parser.parse_args(argv)
    try:
        if args.command == "new":
            print(scaffold(args.slug, args.title, args.root, args.requirements))
            return 0
        if args.command == "adr":
            print(new_adr(resolve_package(args.package, args.root), args.title))
            return 0
        if args.command == "check":
            return report(check_package(args.package, args.final), f"OK {args.package}")
        if args.command == "connect":
            return cmd_connect(args)
        return report(validate(), "OK framework")
    except ArchError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
