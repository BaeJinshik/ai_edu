# 결정 기록 — 사용자가 내린 판단과 까닭

형식: `날짜 · 결정 · 까닭 · 근거`

- 2026-12-14 · **한 번에 올린다. 막히면 사용자에게 문의한다** · 교안 챌린지의 접근을 유지한다. 공식 문서는 한 판씩을 권하고 Wagtail 2.16(Python ≤3.10)과 8.1(Python ≥3.11) 사이에 직접 건널 짝이 없어 막힐 가능성이 크므로, 막힌 지점에서 멈추고 사용자가 단계적 전환 여부를 정한다 · `notes/REFERENCES.md` §1
- 2026-12-14 · **Django는 6.0** · 요청서의 「Django 6」에 가깝고 Wagtail 8.1 · django-debug-toolbar 8.0.0 모두 지원한다 · `notes/REFERENCES.md` §1
- 2026-12-14 · **MCP는 추천대로**: 지금은 설치하지 않는다. ☰ 메뉴 등 브라우저 동작 확인은 먼저 이 세션의 브라우저 도구(Claude in Chrome · 내장 브라우저)로 하고, 부족할 때만 Playwright MCP를 검토한다. Context7 · wagtail-mcp는 쓰지 않는다 · 공식 URL을 직접 읽으면 같은 근거를 얻고, wagtail-mcp는 v3 API 프로토타입이다 · `notes/REFERENCES.md` §3
- 2026-12-14 · **웹 허용 목록을 settings에 둔다** · 매 참조마다 확인 창이 뜨지 않게. 허용 도메인은 `.claude/settings.json`의 `WebFetch(domain:…)` 참고
- 2026-12-14 · **참조 목록(§2)은 변경 없음** · 사용자가 확정 · `notes/REFERENCES.md` §2
