#!/usr/bin/env python3
"""Export a Grok Bot workbench into a redacted, shareable template.

A "workbench" is the working set that makes a Grok Bot installation useful:
the roster of agents (front-door bot + specialists), the skills they load and
the workflows they follow. This tool reads a Grok Bot data directory (or a
backup of one), drops everything that is not portable (conversations, machine
settings, account scopes) and writes a small, redacted template that can be
committed, reviewed and reused on another machine.

    python3 export_workbench.py ~/grokbot-backup --out ./out

Redaction is on by default: e-mails, @handles, absolute home paths, UUIDs and
anything that looks like a credential are replaced. Redaction is best effort,
not a guarantee — read the diff before you push.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any, Iterable

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
HANDLE_RE = re.compile(r"(?<![\w@])@[A-Za-z0-9_]{3,}")
UUID_RE = re.compile(
    r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
    r"[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"
)
HOME_RE = re.compile(r"/Users/[A-Za-z0-9._-]+")
IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
SECRET_KEY_RE = re.compile(
    r"(token|secret|passw|api[-_]?key|cookie|session|credential|private[-_]?key)",
    re.IGNORECASE,
)
SECRET_VALUE_RE = re.compile(
    r"(gh[pousr]_[A-Za-z0-9]{16,}|sk-[A-Za-z0-9-_]{16,}|xai-[A-Za-z0-9]{16,})"
)

DROPPED_TOP_LEVEL = ("conversations", "workspace-drafts", "configs", "reference")


class Redactor:
    """Deterministic replacement of personally identifying text."""

    def __init__(self, terms: Iterable[str] = ()) -> None:
        self.terms = sorted({t for t in terms if t}, key=len, reverse=True)
        self._uuids: dict[str, str] = {}
        self.hits: dict[str, int] = {}

    def _count(self, kind: str) -> None:
        self.hits[kind] = self.hits.get(kind, 0) + 1

    def short_id(self, value: str) -> str:
        """Map a UUID to a stable, non-reversible label (agent-3f9c40)."""
        if value not in self._uuids:
            digest = hashlib.sha1(value.encode()).hexdigest()[:6]
            self._uuids[value] = f"id-{digest}"
        return self._uuids[value]

    def text(self, value: str) -> str:
        if not isinstance(value, str):
            return value
        for term in self.terms:
            if term in value:
                value = value.replace(term, "<redacted>")
                self._count("term")
        value = UUID_RE.sub(lambda m: self.short_id(m.group(0)), value)
        value = EMAIL_RE.sub("<email>", value)
        value = HANDLE_RE.sub("<handle>", value)
        value = HOME_RE.sub("~", value)
        value = IP_RE.sub("<ip>", value)
        value = SECRET_VALUE_RE.sub("<secret>", value)
        return value

    def config(self, data: Any) -> Any:
        """Recursively drop credential-looking keys and redact the rest."""
        if isinstance(data, dict):
            out = {}
            for key, val in data.items():
                if SECRET_KEY_RE.search(str(key)):
                    continue
                out[key] = self.config(val)
            return out
        if isinstance(data, list):
            return [self.config(item) for item in data]
        return self.text(data)

    def scan(self, text: str) -> list[str]:
        """Return the redaction classes still present in an output file."""
        problems = []
        if EMAIL_RE.search(text):
            problems.append("email")
        if UUID_RE.search(text):
            problems.append("uuid")
        if HOME_RE.search(text):
            problems.append("home-path")
        if IP_RE.search(text):
            problems.append("ip-address")
        if SECRET_VALUE_RE.search(text):
            problems.append("secret")
        return problems


def read_front_matter(path: Path) -> dict[str, str]:
    """Read the small YAML subset used by SKILL.md (name/description)."""
    try:
        raw = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {}
    lines = raw.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    meta: dict[str, str] = {}
    key = None
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if re.match(r"^[A-Za-z_][\w-]*:", line):
            key, _, value = line.partition(":")
            key = key.strip()
            meta[key] = value.strip()
        elif key and line.startswith((" ", "\t")):
            meta[key] = (meta[key] + " " + line.strip()).strip()
    for key, value in meta.items():
        # Strip the block scalar marker ("", ">-", "|+", ...) left by folding.
        meta[key] = re.sub(r"^[>|][-+]?\s*", "", value).strip()
    return meta


def collect_skills(root: Path, folder: str) -> list[dict[str, str]]:
    base = root / folder
    if not base.is_dir():
        return []
    skills = []
    for path in sorted(base.glob("*/SKILL.md")):
        meta = read_front_matter(path)
        skills.append(
            {
                "slug": path.parent.name,
                "name": meta.get("name", path.parent.name),
                "description": meta.get("description", ""),
            }
        )
    return skills


def collect_agents(root: Path) -> list[dict[str, str]]:
    base = root / "agents"
    if not base.is_dir():
        return []
    agents = []
    for path in sorted(base.glob("*/profile.json")):
        try:
            profile = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        agents.append(
            {
                "id": path.parent.name,
                "name": profile.get("name") or path.parent.name,
                "description": profile.get("description") or "",
                "harness": profile.get("harness") or "",
            }
        )
    return agents


def build_workbench(
    root: Path, redactor: Redactor, include_skill_bodies: bool, include_skills: bool
) -> dict:
    agents = []
    for agent in collect_agents(root):
        agents.append(
            {
                "id": redactor.short_id(agent["id"]),
                "name": redactor.text(agent["name"]),
                "description": redactor.text(agent["description"]),
                "harness": agent["harness"],
            }
        )
    skills = [
        {key: redactor.text(val) for key, val in skill.items()}
        for skill in collect_skills(root, "managed-skills")
    ]
    workflows = [
        {key: redactor.text(val) for key, val in flow.items()}
        for flow in collect_skills(root, "workflows")
    ]
    return {
        "generated_by": "export_workbench.py",
        "agents": agents,
        "skill_count": len(skills),
        "skills": skills if include_skills else [],
        "workflows": workflows,
        "include_skill_bodies": include_skill_bodies,
    }


def render_agents_md(workbench: dict) -> str:
    lines = ["# Agent roster", ""]
    lines.append(f"{len(workbench['agents'])} agents in this workbench.")
    lines += ["", "| Agent | Harness | Role |", "| --- | --- | --- |"]
    for agent in workbench["agents"]:
        role = re.sub(r"\s+", " ", agent["description"]).replace("|", "/").strip()
        role = role or "—"
        lines.append(
            f"| {agent['name']} | {agent['harness'] or '—'} | {role[:160]} |"
        )
    return "\n".join(lines) + "\n"


def render_readme_md(workbench: dict) -> str:
    return f"""# Grok Bot workbench template

Redacted export of a personal Grok Bot workbench: {len(workbench['agents'])} agents,
{workbench['skill_count']} installed skills and {len(workbench['workflows'])} workflows.

The point of the export is the *shape*, not the content: one front-door bot that
receives every task, a set of specialists it dispatches to, shared skills that
carry standing rules, and workflows that keep multi-step jobs reproducible.

Regenerate with:

```bash
python3 export_workbench.py /path/to/grokbot-backup --out ./out
```
"""


def write_output(root: Path, out: Path, workbench: dict, redactor: Redactor) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / "workbench.json").write_text(
        json.dumps(workbench, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (out / "AGENTS.md").write_text(render_agents_md(workbench), encoding="utf-8")
    (out / "README.md").write_text(render_readme_md(workbench), encoding="utf-8")

    if not workbench["skills"]:
        remainder = out / "skills"
        if remainder.exists():
            for stale in remainder.glob("*.md"):
                stale.unlink()

    skills_dir = out / "skills"
    if workbench["skills"]:
        skills_dir.mkdir(exist_ok=True)
    for skill in workbench["skills"]:
        body = f"---\nname: {skill['name']}\ndescription: {skill['description']}\n---\n"
        (skills_dir / f"{skill['slug']}.md").write_text(body, encoding="utf-8")

    if workbench["include_skill_bodies"]:
        bodies = out / "bodies"
        bodies.mkdir(exist_ok=True)
        for folder in ("workflows",):
            for path in sorted((root / folder).glob("*/SKILL.md")):
                target = bodies / f"{path.parent.name}.md"
                target.write_text(
                    redactor.text(path.read_text(encoding="utf-8", errors="replace")),
                    encoding="utf-8",
                )


def check_out(out: Path) -> int:
    redactor = Redactor()
    problems = 0
    for path in sorted(out.rglob("*")):
        if not path.is_file():
            continue
        found = redactor.scan(path.read_text(encoding="utf-8", errors="replace"))
        if found:
            problems += 1
            print(f"{path}: still contains {', '.join(found)}", file=sys.stderr)
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "source", type=Path, nargs="?", help="Grok Bot data directory or backup"
    )
    parser.add_argument("--out", type=Path, default=Path("out"), help="output directory")
    parser.add_argument(
        "--redact-term",
        action="append",
        default=[],
        help="extra literal to redact (repeatable), e.g. a hostname",
    )
    parser.add_argument(
        "--include-skills",
        action="store_true",
        help="list installed skills by name (installed skills may belong to xAI)",
    )
    parser.add_argument(
        "--include-skill-bodies",
        action="store_true",
        help="also copy SKILL.md bodies (redacted) into out/bodies",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="only scan an existing --out directory and fail if it leaks",
    )
    args = parser.parse_args(argv)

    if args.check:
        return 1 if check_out(args.out) else 0

    if args.source is None:
        parser.error("a source directory is required unless --check is used")
    if not args.source.is_dir():
        parser.error(f"not a directory: {args.source}")

    redactor = Redactor(args.redact_term)
    workbench = build_workbench(
        args.source, redactor, args.include_skill_bodies, args.include_skills
    )
    write_output(args.source, args.out, workbench, redactor)

    leaked = check_out(args.out)
    print(
        f"wrote {len(workbench['agents'])} agents, {workbench['skill_count']} skills, "
        f"{len(workbench['workflows'])} workflows to {args.out}"
    )
    if leaked:
        print(f"{leaked} file(s) still contain redactable data", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
