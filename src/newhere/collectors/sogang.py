import asyncio
import logging
import re
from dataclasses import dataclass, replace
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

from newhere.models import JobPosting

logger = logging.getLogger(__name__)

BASE_URL = "https://computing.sogang.ac.kr"
CAREER_URL = f"{BASE_URL}/ko/community/career/list"


def parse_sogang_jobs(html: str) -> list[JobPosting]:
    """Extract career-board entries from server-rendered HTML."""
    soup = BeautifulSoup(html, "html.parser")
    table = soup.select_one(".board-list table")

    if table is None:
        raise ValueError("Sogang career listing table not found")

    rows = table.select("tbody tr:has(td:not([colspan]))")
    jobs: dict[tuple[str, str], JobPosting] = {}

    for row in rows:
        link = row.select_one("td.board-list-title a[href]")

        if link is None:
            continue

        href = link.get("href")
        if not isinstance(href, str):
            continue

        try:
            url = urljoin(CAREER_URL, href)
            path = urlparse(url).path
        except ValueError:
            continue

        match = re.fullmatch(r"/(?:ko|en)/community/career/detail/([0-9]+)/?", path)
        title = link.get_text(" ", strip=True)

        if match is None or not title or not url.startswith(f"{BASE_URL}/"):
            continue

        job = JobPosting(
            source="sogang",
            external_id=match.group(1),
            title=title,
            url=url,
        )
        jobs.setdefault(job.identity, job)

    if rows and not jobs:
        raise ValueError("Sogang career listing has rows but no recognizable jobs")

    return list(jobs.values())


class SogangCollector:
    """Collect the first page of Sogang University's career board."""

    def __init__(self, delay: float = 1.0) -> None:
        self.delay = delay

    async def collect(self) -> list[JobPosting]:
        async with httpx.AsyncClient(
            timeout=20.0,
            follow_redirects=True,
        ) as client:
            response = await client.get(CAREER_URL)
            response.raise_for_status()

            jobs = parse_sogang_jobs(response.text)
            enriched_jobs: list[JobPosting] = []

            for job in jobs:
                await asyncio.sleep(self.delay)

                try:
                    detail_response = await client.get(job.url)
                    detail_response.raise_for_status()

                    detail = parse_sogang_detail(
                        detail_response.text, page_url=str(detail_response.url)
                    )

                    enriched_jobs.append(
                        replace(
                            job,
                            description=detail.description,
                            external_links=detail.links,
                        )
                    )

                except (httpx.HTTPError, ValueError):
                    logger.exception(
                        "Failed to fetch Sogang posting %s",
                        job.external_id,
                    )
                    enriched_jobs.append(job)

            return enriched_jobs


@dataclass(frozen=True, slots=True)
class SogangDetail:
    description: str
    links: tuple[str, ...]


def parse_sogang_detail(html: str, *, page_url: str) -> SogangDetail:
    """Extract a career post's main text and external links."""
    soup = BeautifulSoup(html, "html.parser")

    content = soup.select_one(".board-detail-reading-area .sg-content")

    if content is None:
        raise ValueError("Sogang detail content not found")

    description = content.get_text("\n", strip=True)

    links: list[str] = []

    for anchor in content.select("a[href]"):
        href = anchor.get("href")

        if not isinstance(href, str):
            continue

        href = href.strip()
        if not href or href.startswith("#"):
            continue

        try:
            absolute_url = urljoin(page_url, href)
        except ValueError:
            continue

        if (
            absolute_url.startswith(("http://", "https://"))
            and absolute_url not in links
        ):
            links.append(absolute_url)

    return SogangDetail(
        description=description,
        links=tuple(links),
    )
