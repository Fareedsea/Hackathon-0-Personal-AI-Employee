"""Action Item model for vault watcher system."""

from dataclasses import dataclass, asdict, field
from datetime import datetime
from typing import Dict, Any, Optional
import json
import yaml


@dataclass
class ActionItem:
    """Represents an action item detected by a watcher."""

    id: str
    source: str  # "gmail" or "filesystem"
    created_at: str  # ISO 8601 datetime
    processed: bool
    title: str
    content: str
    metadata: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_markdown(cls, filepath: str) -> "ActionItem":
        """Load action item from Markdown file with YAML frontmatter."""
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

        # Extract metadata
        metadata = {}
        for key in list(frontmatter.keys()):
            if key not in ("id", "source", "created_at", "processed", "title", "content"):
                metadata[key] = frontmatter.pop(key)

        # Create ActionItem
        return cls(
            id=frontmatter["id"],
            source=frontmatter["source"],
            created_at=frontmatter["created_at"],
            processed=frontmatter.get("processed", False),
            title=frontmatter.get("title", "Untitled"),
            content=body,
            metadata=metadata,
        )

    def to_markdown(self) -> str:        """Convert action item to Markdown with YAML frontmatter."""
        frontmatter = {
            "id": self.id,
            "source": self.source,
            "created_at": self.created_at,
            "processed": self.processed,
        }

        # Add metadata to frontmatter
        if self.metadata:
            frontmatter.update(self.metadata)

        # Build Markdown
        yaml_str = yaml.dump(frontmatter, default_flow_style=False, sort_keys=False)
        markdown = f"---\n{yaml_str}---\n\n# {self.title}\n\n{self.content}"
        return markdown

    def save(self, filepath: str) -> None:
        """Save action item to Markdown file."""
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(self.to_markdown())

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)

    def __repr__(self):
        """String representation."""
        return f"ActionItem(id={self.id}, source={self.source}, title={self.title[:30]}...)"
