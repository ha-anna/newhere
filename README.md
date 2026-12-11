# 『 newhere · 뉴히어 』

newhere watches company career pages, matches new postings to your profile, and emails you when something worth applying to shows up.

Job boards in Korea are scattered. Many internships only appear on a company's own careers page or a university board, and they close fast. newhere checks those pages on a schedule so you don't have to.

> **Status: early development.** The job model and the first collector (Sogang University's career board) work and are tested. Storage, matching, notifications and scheduling are next.

## How it works

```
collectors  →  storage  →  matching  →  notifications
(fetch +       (SQLite,     (score vs     (instant alert +
 normalize)     dedupe)      profile)      daily digest)
```

1. **Collect.** Each source has a collector that fetches its listings and turns them into a shared `JobPosting` model. Collectors follow one `JobCollector` interface, so adding a new site doesn't touch the rest of the pipeline.
2. **Store.** Postings are saved in SQLite and deduplicated by `(source, external_id)`, so only new postings move on.
3. **Match.** New postings are scored against your profile (role, field, employment type, company).
4. **Notify.** High-priority matches trigger an alert after the scan that found them. Everything else goes into one evening digest with deadlines and links.

## Roadmap

- [x] Dev environment, CI and code quality tooling
- [x] Core `JobPosting` model and `JobCollector` interface
- [x] Sogang University career board collector (listing + detail pages, with fixture-based tests)
- [ ] SQLite storage and deduplication
- [ ] Profile-based matching
- [ ] Email notifications: instant alerts and daily digest
- [ ] Scheduled scans
- [ ] More collectors: NAVER, Karrot, and other company career pages

## Getting started

Requires Python 3.12 and [uv](https://docs.astral.sh/uv/). Or open the repo in the included dev container, which has everything set up.

```bash
make install   # install dependencies
make check     # lint, format check, type check and tests
```

Other commands:

| Command | What it does |
| :--- | :--- |
| `make format` | Fix lint issues and format code |
| `make test` | Run tests |
| `make coverage` | Run tests with a coverage report |
| `make typecheck` | Run mypy in strict mode on `src/` |

## Project structure

```
src/newhere/
  models.py         JobPosting and EmploymentType
  collectors/       JobCollector interface + one module per source
  storage/          (planned) SQLite persistence
  matching/         (planned) profile matching
  notifications/    (planned) email alerts and digests
tests/
  fixtures/         Saved HTML pages so parser tests don't hit the network
```

## Stack

| Tool | Used for |
| :--- | :--- |
| Python 3.12 | Language |
| httpx + Beautiful Soup | Async fetching and HTML parsing |
| uv | Dependencies and virtual environments |
| Ruff | Linting and formatting |
| mypy | Type checking (`disallow_untyped_defs` on) |
| pytest + pytest-httpx | Tests, with HTTP calls mocked |
| Dev Containers | Reproducible development environment |
| GitHub Actions | Runs `make check` on every push and pull request |

## Scraping politely

Collectors read only public pages, wait between requests (1 second by default), and fetch the first listing page rather than crawling a whole site. If you run newhere against a site, check its terms and `robots.txt` first.
