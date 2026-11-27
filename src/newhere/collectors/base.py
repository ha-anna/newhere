from typing import Protocol

from newhere.models import JobPosting


class JobCollector(Protocol):
    """Interface for collecting jobs from an external source."""

    async def collect(self) -> list[JobPosting]:
        """Fetch and normalize currently available job postings."""
        ...
