from newhere.collectors.sogang import parse_sogang_jobs


def test_mixed_language_title() -> None:
    html = """
    <div class="board-list">
      <table>
        <tbody>
          <tr>
            <td class="board-list-title">
              <a href="/en/community/career/detail/3442">
                [당근] Software Engineer, Backend (인턴) - 숏폼 채용
              </a>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    """

    jobs = parse_sogang_jobs(html)

    assert jobs[0].title == ("[당근] Software Engineer, Backend (인턴) - 숏폼 채용")
