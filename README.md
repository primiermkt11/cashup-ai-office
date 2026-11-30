# 🏢 캐시업 AI 오피스

`index.html` + `assets/`(캐릭터 이미지) 로 동작하는 캐시업 운영 대시보드입니다. 외부 라이브러리·폰트 없이 열리며, 오피스 그림은 페이지 안에 인라인 SVG로 들어 있습니다.

- 저장소: https://github.com/primiermkt11/cashup-ai-office (public · `main`)
- 라이브 페이지(GitHub Pages): https://primiermkt11.github.io/cashup-ai-office/

## 여는 방법
- 웹: 위 라이브 페이지 주소를 열고 아이디·비밀번호로 로그인합니다.
- PC: `index.html` 더블클릭 (Chrome/Edge/Safari)
- 휴대폰: 파일을 열면 브라우저에서 바로 보입니다. 홈 화면에 추가하면 앱처럼 쓸 수 있습니다.

## 로그인 게이트
- 페이지에 들어가면 먼저 로그인 카드가 뜨고, 허용된 계정만 오피스 화면이 열립니다.
- 비밀번호는 파일에 남지 않습니다. `솔트 + 아이디 + 비밀번호`의 **SHA-256 해시**만 `index.html` 의 `AUTH_SALT` / `AUTH_HASH` 에 들어 있고, 브라우저의 `crypto.subtle.digest` 로 같은 해시를 만들어 비교합니다.
- 로그인에 성공하면 `sessionStorage` 에 인증 표시를 저장해, 그 탭에서는 새로고침해도 유지됩니다. (탭을 닫으면 다시 로그인)
- 오른쪽 위 **🔒 로그아웃** 버튼을 누르면 인증 표시를 지우고 로그인 화면으로 돌아갑니다.
- 비밀번호를 바꾸려면: 새 비밀번호로 `SHA-256(AUTH_SALT + "|" + 아이디 + "|" + 비밀번호)` 를 계산해 `AUTH_HASH` 값만 바꿔 주면 됩니다.
  ```
  python3 -c "import hashlib;print(hashlib.sha256('cshp\$2026\$ai-office\$v1|아이디|비밀번호'.encode()).hexdigest())"
  ```
- ⚠️ 이 게이트는 **화면 잠금**입니다. public 저장소이므로 소스를 열면 페이지 구조는 볼 수 있고, 해시도 공개됩니다. 정말 감춰야 하는 자료는 저장소에 두지 말고 별도 서버 인증을 쓰는 것이 안전합니다.

## 구성
- **로비**: 비즈머니 잔액 · 연장 진행률(28/28, 잔여 0건) · 신규 광고 등록(7/8) · 다음 자동 체크 · 총괄 처리 건 KPI + 3D 피규어 오피스(🥕 주황 띠 당근맨 / 💰 보라 띠 머니체크맨 / 🥔 파란 띠 포테이토맨총괄 / 🐭 쥐 사부 신-스프린터사부 / 🔴 빨간 띠 라파엘로커팅맨) + 멤버 카드 + 당근 설정 617~624행 등록 현황 + 마감 캘린더
- **작업 보드**: 30건 전체/완료 28/총괄 2/남은 0 필터, 검색, 각 행에서 스마트스토어 상품으로 바로 이동, 비즈머니 체크 로그, 연장 완료 현황
- **자동 스케줄**: 머니체크맨(매일 13:00 · 20만원 이하 알람 · 금요일/공휴일 전날 필수 보고), 당근맨 연장 처리 절차, 총괄 직접 처리, 신-스프린터사부 신규 광고 등록 절차, 라파엘로커팅맨 모바일 상품카드 커팅·썸네일 추출 절차, 오늘의 체크리스트

## 캐릭터 이미지 (`assets/`)
3D 피규어 렌더를 배경 제거·축소해 웹용으로 넣었습니다. 같은 그림을 오피스 뷰·멤버 카드·아바타·배지에 함께 씁니다.

| 캐릭터 | 큰 그림 (오피스) | 얼굴 (아바타) |
|---|---|---|
| 당근맨 (주황 띠) | `assets/char-carrot-lg.webp` | `assets/char-carrot-sm.webp` |
| 머니체크맨 (보라 띠) | `assets/char-purple-lg.webp` | `assets/char-purple-sm.webp` |
| 포테이토맨총괄 (파란 띠) | `assets/char-blue-lg.webp` | `assets/char-blue-sm.webp` |
| 신-스프린터사부 (쥐) | `assets/char-splinter-lg.webp` | `assets/char-splinter-sm.webp` |
| 라파엘로커팅맨 (빨간 띠) | `assets/char-red-lg.webp` | `assets/char-red-sm.webp` |

## 데이터
- 연장 완료 반영: 2026-11-30 17:22 (Asia/Seoul) — 연장 28건 전부 완료(잔여 0건)
- 비즈머니: 1,100,150원 (2026-11-30 16:24 확인값, 안전 기준 200,000원)
- 신규 광고 등록(당근 설정 시트): 617~623행 7건 완료 → 624행(청송홈골농원 사과 증량) 1건 남음, 2026-12-01 00:00 기준
- 발주시트: 로직의힘X당근리워드25년 — 체크포인트1~끝 1867~1895행 + 1737~1740행(마스크 4건), 연장 28건 + 총괄 직접 2건

## 다시 그리기 (선택)
`build_scene.py`가 오피스 SVG를 만들어 `index.html`의 `<!--SCENE_START--> ~ <!--SCENE_END-->` 사이에 넣는 구조입니다. 캐릭터 위치나 소품을 바꾸려면 이 파일을 고친 뒤 SVG를 다시 넣으면 됩니다. (페이지 자체는 이미 완성된 SVG를 담고 있어 이 파일 없이도 동작합니다.)

```
cd cashup-ai-office && python3 - <<'PY'
import re, build_scene
svg = build_scene.build()
html = open('index.html', encoding='utf-8').read()
open('index.html','w',encoding='utf-8').write(
    re.sub(r'(<!--SCENE_START-->).*?(<!--SCENE_END-->)', lambda m: m.group(1)+svg+m.group(2), html, flags=re.S))
PY
```

## 스크린샷
검증용 캡처는 저장소에 올리지 않고 `screenshots/` 폴더에만 둡니다.
