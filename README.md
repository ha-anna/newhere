# 『 newhere · 뉴히어 』 
newhere is a personalized job discovery platform that monitors career pages, matches opportunities to your profile, and sends timely alerts.


## Stack
| Component|	Choice |	Why |
| :--- | :---: | ---: |
| Python |	3.12 |	Stable baseline with broad compatibility |
| Environment |	Dev Containers |	Reproducible development |
| Dependency management |	uv |	Fast package and environment management |
| Linting |	Ruff |	Replaces most Flake8-style checks |
| Formatting |	Ruff formatter |	Consistent Python formatting |
| Testing |	pytest |	Standard Python testing framework |
| Type checking |	mypy |	Catch type-related mistakes |
| Automation |	Makefile |	Consistent development commands |
| Git hooks |	pre-commit |	Checks before commits |
| CI |	GitHub Actions |	Automatically run checks on PRs |


| Domain | Purpose | Priority |
| :--- | :---: | ---: |
| `newhere.kr` |	Main website and Korean brand |	Buy first|
| `joinnewhere.here` |	Memorable marketing URL, redirecting to main website |	Buy if reasonably priced|


```
{
  "check_every_hours": 24,
  "notification_channel": "email"
}
```


Build a small, reliable Python service monitoring NAVER first, with SQLite and Telegram notifications. Once that works, add Karrot and other career websites through a shared collector interface.




## Notifications

1. Instant alerts — An email shortly after the next scheduled scan discovers a high-priority match, such as an AI/ML internship at NAVER or a backend internship at Karrot.

2. Daily digest — One email each evening summarizing all new opportunities, including lower-priority matches, application deadlines, and links.

