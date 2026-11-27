from pathlib import Path

import pytest
from pytest_httpx import HTTPXMock

from newhere.collectors.sogang import (
    CAREER_URL,
    SogangCollector,
    parse_sogang_jobs,
)

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "sogang"

LIST_HTML = (FIXTURE_DIR / "listing.html").read_text(encoding="utf-8")
DETAIL_HTML = (FIXTURE_DIR / "detail.html").read_text(encoding="utf-8")
SECOND_DETAIL_HTML = (FIXTURE_DIR / "second_detail.html").read_text(encoding="utf-8")


@pytest.mark.asyncio
async def test_collect_enriches_jobs(
    httpx_mock: HTTPXMock,
) -> None:
    httpx_mock.add_response(
        url=CAREER_URL,
        text=LIST_HTML,
    )
    httpx_mock.add_response(
        url=("https://computing.sogang.ac.kr/en/community/career/detail/3442"),
        text=DETAIL_HTML,
    )
    httpx_mock.add_response(
        url=("https://computing.sogang.ac.kr/en/community/career/detail/3441"),
        text=SECOND_DETAIL_HTML,
    )

    jobs = await SogangCollector(delay=0).collect()

    assert len(jobs) == 2

    first = jobs[0]
    assert first.identity == ("sogang", "3442")
    assert "Software Engineer, Backend" in first.title
    assert first.description is not None
    assert "재학생·졸업생 모두 지원 가능" in first.description
    assert first.external_links == ("https://careers.daangn.com/jobs/role/8206277003/",)
    assert first.application_url is None

    second = jobs[1]
    assert second.identity == ("sogang", "3441")
    assert second.description is not None
    assert "Product Builder Internship" in second.description
    assert second.application_url is None

    assert len(httpx_mock.get_requests()) == 3


@pytest.mark.asyncio
async def test_collect_survives_detail_failure(
    httpx_mock: HTTPXMock,
) -> None:
    httpx_mock.add_response(
        url=CAREER_URL,
        text=LIST_HTML,
    )

    httpx_mock.add_response(
        url=("https://computing.sogang.ac.kr/en/community/career/detail/3442"),
        status_code=500,
    )

    httpx_mock.add_response(
        url=("https://computing.sogang.ac.kr/en/community/career/detail/3441"),
        text=SECOND_DETAIL_HTML,
    )

    jobs = await SogangCollector(delay=0).collect()

    assert len(jobs) == 2

    # Failed detail request: keep the original listing.
    assert jobs[0].identity == ("sogang", "3442")
    assert jobs[0].description is None
    assert jobs[0].application_url is None

    # Successful detail request: enrich normally.
    assert jobs[1].identity == ("sogang", "3441")
    assert jobs[1].description is not None
    assert "Product Builder Internship" in jobs[1].description


@pytest.mark.asyncio
async def test_collect_handles_invalid_detail_html(
    httpx_mock: HTTPXMock,
) -> None:
    httpx_mock.add_response(
        url=CAREER_URL,
        text=LIST_HTML,
    )

    httpx_mock.add_response(
        url=("https://computing.sogang.ac.kr/en/community/career/detail/3442"),
        text="<html><body>Unexpected structure</body></html>",
    )

    httpx_mock.add_response(
        url=("https://computing.sogang.ac.kr/en/community/career/detail/3441"),
        text=SECOND_DETAIL_HTML,
    )

    jobs = await SogangCollector(delay=0).collect()

    assert len(jobs) == 2
    assert jobs[0].description is None
    assert jobs[1].description is not None


def test_parse_deduplicates_korean_and_english_detail_urls() -> None:
    duplicate = """
    <tr><td class="board-list-title">
        <a href="/ko/community/career/detail/3442/">한국어 공고</a>
    </td></tr>
    """
    jobs = parse_sogang_jobs(LIST_HTML.replace("<tbody>", "<tbody>" + duplicate))

    assert [job.external_id for job in jobs] == ["3442", "3441"]
    assert jobs[0].title == "한국어 공고"


def test_parse_rejects_unrecognized_posting_rows() -> None:
    html = LIST_HTML.replace("/en/community/career/detail/", "/changed/")

    with pytest.raises(ValueError, match="no recognizable jobs"):
        parse_sogang_jobs(html)


def test_parse_accepts_empty_board() -> None:
    html = """
    <div class="board-list"><table><tbody>
        <tr><td colspan="6">게시물이 없습니다.</td></tr>
    </tbody></table></div>
    """

    assert parse_sogang_jobs(html) == []
