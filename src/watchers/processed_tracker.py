"""Processed ID tracker for duplicate prevention."""

import json
import logging
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)


class ProcessedTracker:
    """Tracks processed item IDs to prevent duplicates.

    Stores IDs in JSON file at vault/Logs/processed-ids.json
    """

    def __init__(self, vault_path: str):
        """Initialize tracker.

        Args:
            vault_path: Path to Obsidian vault
        """
        self.vault_path = Path(vault_path)
        self.tracker_file = self.vault_path / "Logs" / "processed-ids.json"
        self.data = {}

    def load(self) -> None:
        """Load processed IDs from JSON file."""
        if self.tracker_file.exists():
            try:
                with open(self.tracker_file, "r", encoding="utf-8") as f:
                    self.data = json.load(f)
                logger.debug(f"Loaded processed IDs: {len(self.data)} categories")
            except json.JSONDecodeError as e:
                logger.warning(f"Corrupted processed-ids.json, reinitializing: {e}")
                self.data = {}
        else:
            logger.debug("No processed IDs file found, creating new")
            self.data = {}

    def save(self) -> None:
        """Save processed IDs to JSON file (atomic write)."""
        # Ensure Logs directory exists
        self.tracker_file.parent.mkdir(parents=True, exist_ok=True)

        # Write to temp file first
        temp_file = self.tracker_file.with_suffix(".tmp")
        try:
            with open(temp_file, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2)

            # Atomic rename
            temp_file.replace(self.tracker_file)
            logger.debug(f"Saved processed IDs: {len(self.data)} categories")
        except Exception as e:
            logger.error(f"Error saving processed IDs: {e}")
            if temp_file.exists():
                temp_file.unlink()
            raise

    def has(self, watcher_type: str, item_id: str) -> bool:
        """Check if item ID has been processed.

        Args:
            watcher_type: Type of watcher ("gmail" or "filesystem")
            item_id: ID of item to check

        Returns:
            True if item has been processed, False otherwise
        """
        if watcher_type not in self.data:
            return False
        return item_id in self.data[watcher_type].get("ids", [])

    def add(self, watcher_type: str, item_id: str) -> None:
        """Mark item ID as processed.

        Args:
            watcher_type: Type of watcher ("gmail" or "filesystem")
            item_id: ID of item to mark as processed
        """
        if watcher_type not in self.data:
            self.data[watcher_type] = {"ids": [], "last_update": ""}

        # Add ID if not already present
        if item_id not in self.data[watcher_type]["ids"]:
            self.data[watcher_type]["ids"].append(item_id)

            # Keep only last 1000 IDs (FIFO)
            if len(self.data[watcher_type]["ids"]) > 1000:
                self.data[watcher_type]["ids"] = self.data[watcher_type]["ids"][-1000:]

            # Update timestamp
            self.data[watcher_type]["last_update"] = datetime.utcnow().isoformat()
            logger.debug(f"Added processed ID: {watcher_type}/{item_id}")

    def clear(self, watcher_type: str = None) -> None:
        """Clear processed IDs for a watcher type or all watchers.

        Args:
            watcher_type: Type of watcher to clear, or None to clear all
        """
        if watcher_type:
            if watcher_type in self.data:
                del self.data[watcher_type]
                logger.info(f"Cleared processed IDs for {watcher_type}")
        else:
            self.data = {}
            logger.info("Cleared all processed IDs")

    def __repr__(self):
        """String representation."""
        total_ids = sum(len(v.get("ids", [])) for v in self.data.values())
        return f"ProcessedTracker({total_ids} IDs in {len(self.data)} categories)"
