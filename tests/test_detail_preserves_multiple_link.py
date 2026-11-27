from newhere.collectors.sogang import parse_sogang_detail


def test_detail_preserves_multiple_links() -> None:
    html = """
    <div class="board-detail-reading-area">
        <div class="sg-content">
            <p>
                <a href="https://example.com/about">
                    회사 소개
                </a>
            </p>
            <p>
                <a href="https://example.com/careers">
                    채용 공고
                </a>
            </p>
            <p>
                <a href="https://example.com/apply">
                    지원하기
                </a>
            </p>
            <a href="apply">Relative link</a>
            <a href="#deadline">Fragment</a>
            <a href="">Empty</a>
        </div>
    </div>
    """

    detail = parse_sogang_detail(
        html, page_url="https://computing.sogang.ac.kr/ko/community/career/detail/3442"
    )

    assert detail.links == (
        "https://example.com/about",
        "https://example.com/careers",
        "https://example.com/apply",
        "https://computing.sogang.ac.kr/ko/community/career/detail/apply",
    )
