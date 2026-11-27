from datetime import UTC, datetime

import pytest

from newhere.models import EmploymentType, JobPosting


@pytest.fixture
def sample_job() -> JobPosting:
    return JobPosting(
        source="naver",
        external_id="12345",
        company="NAVER",
        title="Backend Engineer Intern",
        url="https://example.com/jobs/12345",
    )


def test_job_posting_required_fields(sample_job: JobPosting) -> None:
    assert sample_job.source == "naver"
    assert sample_job.external_id == "12345"
    assert sample_job.company == "NAVER"
    assert sample_job.title == "Backend Engineer Intern"


def test_job_posting_optional_defaults(sample_job: JobPosting) -> None:
    assert sample_job.location is None
    assert sample_job.description is None
    assert sample_job.deadline is None
    assert sample_job.first_seen_at is None
    assert sample_job.employment_type == EmploymentType.UNKNOWN


def test_job_identity(sample_job: JobPosting) -> None:
    assert sample_job.identity == ("naver", "12345")


def test_same_external_id_different_sources() -> None:
    naver_job = JobPosting(
        source="naver",
        external_id="123",
        company="NAVER",
        title="Software Engineer",
        url="https://example.com/naver/123",
    )

    karrot_job = JobPosting(
        source="karrot",
        external_id="123",
        company="Karrot",
        title="Software Engineer",
        url="https://example.com/karrot/123",
    )

    assert naver_job.identity != karrot_job.identity


def test_same_identity_can_have_updated_content() -> None:
    original = JobPosting(
        source="naver",
        external_id="123",
        company="NAVER",
        title="Software Engineer",
        url="https://example.com/jobs/123",
    )

    updated = JobPosting(
        source="naver",
        external_id="123",
        company="NAVER",
        title="Senior Software Engineer",
        url="https://example.com/jobs/123",
    )

    assert original.identity == updated.identity
    assert original != updated


def test_job_posting_is_immutable(sample_job: JobPosting) -> None:
    with pytest.raises(AttributeError):
        sample_job.title = "Updated Title"  # type: ignore[misc]


def test_employment_type_values() -> None:
    assert EmploymentType.INTERNSHIP.value == "internship"
    assert EmploymentType.FULL_TIME.value == "full_time"
    assert EmploymentType.PART_TIME.value == "part_time"


def test_job_posting_with_optional_fields() -> None:
    deadline = datetime(2026, 12, 31, 23, 59, tzinfo=UTC)

    job = JobPosting(
        source="karrot",
        external_id="abc123",
        company="Karrot",
        title="Backend Engineer",
        url="https://example.com/jobs/abc123",
        location="Seoul, South Korea",
        employment_type=EmploymentType.FULL_TIME,
        deadline=deadline,
    )

    assert job.location == "Seoul, South Korea"
    assert job.employment_type is EmploymentType.FULL_TIME
    assert job.deadline == deadline
