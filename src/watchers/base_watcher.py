"""Base watcher abstract class."""

import logging
from abc import ABC, abstractmethod
from typing import List
from datetime import datetime
from src.models.action_item import ActionItem
from src.watchers.processed_tracker import ProcessedTracker


logger = logging.getLogger(__name__)


class BaseWatcher(ABC):
    """Abstract base class for all watchers.

    Implements Template Method pattern for watcher execution loop.
    Subclasses must implement check_for_updates() and create_action_file().
    """

    def __init__(self, watcher_type: str, vault_path: str, poll_interval: int = 300):
        """Initialize watcher.

        Args:
            watcher_type: Type of watcher ("gmail" or "filesystem")
            vault_path: Path to Obsidian vault
            poll_interval: Polling interval in seconds
        """
        self.watcher_type = watcher_type
        self.vault_path = vault_path
        self.poll_interval = poll_interval
        self.processed_tracker = ProcessedTracker(vault_path)
        self.last_run_time = None

    @abstractmethod
    def check_for_updates(self) -> List[ActionItem]:
        """Check external source for new items.

        Must be implemented by subclasses.

        Returns:
            List of new ActionItem objects detected since last run
        """
        pass

    @abstractmethod
    def create_action_file(self, item: ActionItem) -> None:
        """Create action file in vault for an item.

        Must be implemented by subclasses.

        Args:
            item: ActionItem to save to vault
        """
        pass

    def run_once(self) -> None:
        """Run watcher once (check for updates, create files, update tracker)."""
        try:
            logger.info(f"Running {self.watcher_type} watcher...")

            # Load processed IDs
            self.processed_tracker.load()

            # Check for updates
            items = self.check_for_updates()
            logger.info(f"Found {len(items)} new items")

            # Process each item
            created_count = 0
            skipped_count = 0

            for item in items:
                if self.processed_tracker.has(self.watcher_type, item.id):
                    logger.debug(f"Skipping duplicate item: {item.id}")
                    skipped_count += 1
                else:
                    self.create_action_file(item)
                    self.processed_tracker.add(self.watcher_type, item.id)
                    created_count += 1
                    logger.info(f"Created action item: {item.id}")

            # Save tracker
            self.processed_tracker.save()

            # Update timing
            self.last_run_time = datetime.utcnow().isoformat()
            logger.info(
                f"Watcher run completed: {created_count} created, {skipped_count} skipped"
            )

        except Exception as e:
            logger.error(f"Error in watcher run: {e}", exc_info=True)
            raise

    def __repr__(self):
        """String representation."""
        return f"{self.__class__.__name__}(type={self.watcher_type}, vault={self.vault_path})"
