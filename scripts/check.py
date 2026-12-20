"""Keep the pack honest: one house-rules text, valid skill files.

`python3 scripts/check.py` fails when a skill's copy of the house rules differs
from `house-rules.md`, or when a SKILL.md breaks the Agent Skills format.
`python3 scripts/check.py --write` copies the house rules into every skill first.

Each skill carries its own copy because a skill installed alone (a zip upload,
`npx skills add`) gets only its own folder.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES = ROOT / "house-rules.md"
ALLOWED_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
# Words the house rules forbid a skill from telling an agent to say.
POINTER = "references/house-rules.md"


def frontmatter(text: str) -> dict[str, str]:
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        raise ValueError("no frontmatter")
    fields: dict[str, str] = {}
    for line in lines[1:]:
        if line == "---":
            return fields
        key, sep, value = line.partition(":")
        if not sep:
            raise ValueError(f"bad frontmatter line: {line!r}")
        fields[key.strip()] = value.strip()
    raise ValueError("frontmatter never closes")


def main() -> int:
    write = "--write" in sys.argv[1:]
    rules = RULES.read_text(encoding="utf-8")
    errors: list[str] = []
    skills = sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir())
    if not skills:
        errors.append("no skills found")
    for skill in skills:
        copy = skill / "references" / "house-rules.md"
        if write:
            copy.parent.mkdir(exist_ok=True)
            copy.write_text(rules, encoding="utf-8")
        elif not copy.is_file() or copy.read_text(encoding="utf-8") != rules:
            errors.append(f"{skill.name}: house rules copy differs; run scripts/check.py --write")

        body = (skill / "SKILL.md").read_text(encoding="utf-8")
        try:
            fields = frontmatter(body)
        except ValueError as error:
            errors.append(f"{skill.name}: {error}")
            continue
        if set(fields) - ALLOWED_KEYS:
            errors.append(f"{skill.name}: unknown keys {sorted(set(fields) - ALLOWED_KEYS)}")
        name = fields.get("name", "")
        if name != skill.name or not NAME.match(name) or len(name) > 64:
            errors.append(f"{skill.name}: name must equal the folder name, a-z 0-9 and single hyphens")
        description = fields.get("description", "")
        if not description or len(description) > 1024:
            errors.append(f"{skill.name}: description must be 1 to 1024 characters")
        if POINTER not in body:
            errors.append(f"{skill.name}: SKILL.md must point to {POINTER}")
        if len(body.splitlines()) > 500:
            errors.append(f"{skill.name}: SKILL.md is over 500 lines")

    for error in errors:
        print(error)
    if not errors:
        print(f"ok: {len(skills)} skills")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
