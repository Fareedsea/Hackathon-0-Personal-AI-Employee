"""Plan model for vault watcher system."""

from dataclasses import dataclass, asdict, field
from typing import List, Dict, Any, Optional
import yaml


@dataclass
class Plan:
    """Represents an execution plan generated from an action item."""

    id: str
    action_item_id: str
    priority: str  # "high", "medium", "low"
    estimated_time: int  # minutes
    created_at: str  # ISO 8601 datetime
    completed: bool = False
    title: str = ""
    summary: str = ""
    steps: List[str] = field(default_factory=list)  # ["- [ ] Step 1", "- [ ] Step 2", ...]
    resources: str = ""

    @classmethod
    def from_markdown(cls, filepath: str) -> "Plan":
        """Load plan from Markdown file with YAML frontmatter."""
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        # Parse YAML frontmatter
        if content.startswith("---"):
            parts = content.split("---", 2)
            if len(parts) >= 3:
                frontmatter = yaml.safe_load(parts[1])
                body = parts[2].strip()
            else:
                raise ValueError(f"Invalid frontmatter in {filepath}")
        else:
            raise ValueError(f"No frontmatter found in {filepath}")

        # Parse body sections
        title = ""
        summary = ""
        steps = []
        resources = ""

        sections = body.split("## ")
        title = sections[0].replace("# ", "").strip() if sections else ""

        for section in sections[1:]:
            lines = section.split("\n", 1)
            section_name = lines[0].strip()
            section_content = lines[1].strip() if len(lines) > 1 else ""

            if section_name == "Summary":
                summary = section_content
            elif section_name == "Steps":
                steps = [line.strip() for line in section_content.split("\n") if line.strip().startswith("- [")]
            elif section_name == "Resources":
                resources = section_content

        return cls(
            id=frontmatter["id"],
            action_item_id=frontmatter["action_item_id"],
            priority=frontmatter.get("priority", "medium"),
            estimated_time=frontmatter.get("estimated_time", 30),
            created_at=frontmatter.get("created_at", ""),
            completed=frontmatter.get("completed", False),
            title=title,
            summary=summary,
            steps=steps,
            resources=resources,
        )

    def to_markdown(self) -> str:
        """Convert plan to Markdown with YAML frontmatter."""
        frontmatter = {
            "id": self.id,
            "action_item_id": self.action_item_id,
            "priority": self.priority,
            "estimated_time": self.estimated_time,
            "created_at": self.created_at,
            "completed": self.completed,
        }

        # Build steps markdown
        steps_markdown = "\n".join(self.steps) if self.steps else "- [ ] No steps defined"

        # Build Markdown
        yaml_str = yaml.dump(frontmatter, default_flow_style=False, sort_keys=False)
        markdown = f"""---
{yaml_str}---

# {self.title}

## Summary
{self.summary}

## Steps
{steps_markdown}

## Resources
{self.resources}
"""
        return markdown

    def save(self, filepath: str) -> None:
        """Save plan to Markdown file."""
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(self.to_markdown())

    def add_step(self, step_description: str) -> None:
        """Add a step to the plan (unchecked)."""
        self.steps.append(f"- [ ] {step_description}")

    def check_step(self, step_index: int) -> None:
        """Mark a step as completed."""
        if 0 <= step_index < len(self.steps):
            self.steps[step_index] = self.steps[step_index].replace("[ ]", "[x]")

    def is_complete(self) -> bool:
        """Check if all steps are completed."""
        if not self.steps:
            return False
        return all("[x]" in step or "[X]" in step for step in self.steps)

    def mark_complete(self) -> None:
        """Mark all steps as complete."""
        self.steps = [step.replace("[ ]", "[x]") for step in self.steps]
        self.completed = True

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)

    def __repr__(self):
        """String representation."""
        return f"Plan(id={self.id}, action_item={self.action_item_id}, priority={self.priority})"
