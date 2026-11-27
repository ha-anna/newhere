from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum


class EmploymentType(StrEnum):
    INTERNSHIP = "internship"
    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    CONTRACT = "contract"
    TEMPORARY = "temporary"
    UNKNOWN = "unknown"


"""frozen=True prevents accidental modification of job objects after creation."""
"""slots=True reduces per-instance memory overhead and 
    prevents accidentally adding undeclared attributes"""


@dataclass(frozen=True, slots=True)
class JobPosting:
    """A normalized job posting from an external source."""

    source: str
    external_id: str
    title: str
    url: str

    company: str | None = None
    location: str | None = None
    description: str | None = None
    application_url: str | None = None
    employment_type: EmploymentType = EmploymentType.UNKNOWN
    deadline: datetime | None = None
    first_seen_at: datetime | None = None
    external_links: tuple[str, ...] = ()

    "identity gives one consistent way to identify jobs"

    @property
    def identity(self) -> tuple[str, str]:
        """Identify a posting uniquely within its source."""
        return self.source, self.external_id
