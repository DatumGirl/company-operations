from dataclasses import dataclass
from pathlib import Path
import json


@dataclass(frozen=True)
class SkillMeta:
    id: str
    description: str
    capability: str
    scope: str
    adapter: str
    risk: str
    requires: tuple[str, ...] = ()

    def summary(self):
        return {"id": self.id, "description": self.description,
                "capability": self.capability, "risk": self.risk}


@dataclass(frozen=True)
class LoadedSkill:
    meta: SkillMeta
    instructions: str
    directory: Path

    def reference(self, name: str) -> str:
        # Prevent escaping the trusted skill directory.
        target = (self.directory / "references" / name).resolve()
        root = (self.directory / "references").resolve()
        if not target.is_relative_to(root) or not target.is_file():
            raise ValueError("invalid skill reference")
        return target.read_text(encoding="utf-8")


class SkillCatalog:
    """Level 1: metadata. Level 2: selected SKILL.md. Level 3: explicit references."""

    def __init__(self, directory: Path):
        self.directory = directory.resolve()
        rows = json.loads((directory / "index.json").read_text())
        self.entries = {row["id"]: SkillMeta(**row) for row in rows}
        if len(self.entries) != len(rows):
            raise ValueError("duplicate skill ID")
        self.loaded = []

    def discover(self, scopes, needs, completed=()):
        return sorted((m for m in self.entries.values()
                       if m.scope in scopes and m.capability in needs and set(m.requires) <= set(completed)),
                      key=lambda m: (needs.index(m.capability), m.id))

    def activate(self, skill_id: str, scopes) -> LoadedSkill:
        meta = self.entries[skill_id]
        if meta.scope not in scopes:
            raise PermissionError(f"role cannot activate {skill_id}")
        directory = (self.directory / skill_id).resolve()
        if not directory.is_relative_to(self.directory):
            raise ValueError("invalid skill directory")
        instructions = (directory / "SKILL.md").read_text(encoding="utf-8")
        self.loaded.append(skill_id)
        return LoadedSkill(meta, instructions, directory)
