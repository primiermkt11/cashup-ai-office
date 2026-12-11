#!/usr/bin/env python3
"""🐢 캐시업 닌자거북이 본부 — 하수구 본부 씬 빌더

`index.html` 의 `<!--SCENE_START--> … <!--SCENE_END-->` 사이에 들어가는
하수구 본부 무대 마크업을 만듭니다. 배경은 `assets/sewer-hq.webp`
(원본 `sewer-hq.png` 1200px · WEBP q88 변환본)이고, 그 위에 9명의 3D 피규어를
퍼센트 좌표로 배치합니다. 캐릭터의 숨쉬기·좌우 순찰·말풍선 애니메이션은
`index.html` 의 CSS(`.hq-*`)가 담당합니다.

⚠️ 이 파일은 씬 마크업의 단일 원본입니다. `index.html` 을 손으로 고칠 때도
   SCENE 블록은 여기서 다시 만들어 주세요(자동 업데이트가 덮어쓰지 않도록).

사용법
  python3 build_scene.py                  # /workspace/tmp/hq_scene.html 로 출력
  python3 build_scene.py --inject index.html   # SCENE 마커 사이에 바로 주입
"""
import argparse
import os

# 하수구 본부 배경 (1200 × 960)
BG = "assets/sewer-hq.webp"

# 좌표는 무대(width:100%, aspect-ratio:1200/960) 기준 퍼센트.
#   x : 캐릭터 중심 가로 위치
#   y : 발끝이 닿는 바닥선(세로)
#   w : 이미지 폭(% of 무대 폭) — 높이가 약 15%로 같아지게 aspect 로 계산
#   tip : 머리 위 말풍선(없으면 생략)
ACTORS = [
    # key, 파일, 이름, 이모지, aspect(w/h), x, y, w, sway, delay, tip
    ("potato", "char-blue-lg.webp", "포테이토맨총괄", "🥔", 472 / 560, 31.5, 58.0, 10.1, "6px", "-1.4s", None),
    ("carrot", "char-carrot-lg.webp", "당근맨", "🥕", 440 / 560, 18.0, 65.5, 9.4, "7px", "-0.6s", "12/11 연장 20행 대기"),
    ("coin", "char-shredder-lg.webp", "머니체크맨", "💰", 431 / 560, 62.0, 43.5, 9.3, "5px", "-2.2s", "비즈머니 1,263,570원"),
    ("splinter", "char-splinter-lg.webp", "신-스프린터사부", "🐭", 478 / 560, 67.0, 77.0, 10.2, "9px", "-3.1s", "금·토·일 55행 완료"),
    ("red", "char-red-lg.webp", "라파엘로커팅맨", "✂️", 511 / 560, 74.5, 50.5, 11.0, "6px", "-0.2s", None),
    ("grape", "char-grape-lg.webp", "보라색띠 연장맨", "🟣", 362 / 560, 36.5, 83.5, 7.8, "8px", "-2.7s", None),
    ("april", "char-april-lg.webp", "에이프릴기자", "📰", 239 / 560, 52.5, 93.0, 5.4, "5px", "-1.8s", "키워드 16개 발굴"),
    ("mickey", "char-mickey-lg.webp", "미키마우스", "🐭", 437 / 560, 88.0, 82.0, 8.2, "6px", "-0.9s", "맛팜 키워드 7개"),
    ("batman", "char-batman-lg.webp", "배트맨", "🦇", 383 / 560, 11.5, 47.0, 9.0, "7px", "-2.4s", "금 17:00 · 토 10:30 대조"),
]

# 무대 위 중앙 원형 해치 (배경 그림의 맨홀 위치)
HATCH_X, HATCH_Y = 49.5, 56.8

HEAD = """<div class="hq-stage" id="hqStage">
      <img class="hq-bg" src="assets/sewer-hq.webp" width="1200" height="960" loading="lazy" decoding="async"
           alt="캐시업 닌자거북이 하수구 본부 — 소파, 모니터 데스크, 뮤타젠 탱크, 피자 테이블, 중앙 원형 해치">
      <div class="hq-shade" aria-hidden="true"></div>
"""

TAIL = """      <button class="hq-hatch" id="hatchBtn" type="button" aria-haspopup="dialog" aria-controls="vaultModal"
              aria-label="지하본부 입장 — 비밀 파일함 열기" title="지하본부 입장 (파일함)">
        <span class="hq-hatch-ring" aria-hidden="true"></span>
        <span class="hq-hatch-ring r2" aria-hidden="true"></span>
        <span class="hq-hatch-label">🕳️ 지하본부 입장 <b>파일함</b></span>
      </button>
    </div>"""


def actor(key, src, name, emoji, aspect, x, y, w, sway, delay, tip):
    tip_html = f'\n        <span class="hq-tip">{tip}</span>' if tip else ""
    return f"""      <button class="hq-actor" type="button" data-member="{key}"
              style="--x:{x}%;--y:{y}%;--w:{w}%;--sway:{sway};--d:{delay}" aria-label="{name} — 담당자 카드로 이동">
        <span class="hq-body"><img src="assets/{src}" alt="" loading="lazy" decoding="async"></span>{tip_html}
        <span class="hq-name">{emoji} {name}</span>
      </button>
"""


def build():
    parts = [HEAD]
    for a in ACTORS:
        parts.append(actor(*a))
    parts.append(TAIL)
    return "".join(parts)


def inject(path):
    with open(path, encoding="utf-8") as f:
        html = f.read()
    start_tag, end_tag = "<!--SCENE_START-->", "<!--SCENE_END-->"
    i, j = html.index(start_tag), html.index(end_tag)
    new = html[: i + len(start_tag)] + build() + end_tag + html[j + len(end_tag):]
    with open(path, "w", encoding="utf-8") as f:
        f.write(new)
    print(f"injected {len(build())} chars into {path}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--inject", metavar="INDEX_HTML")
    ap.add_argument("--out", default="/workspace/tmp/hq_scene.html")
    args = ap.parse_args()
    if args.inject:
        inject(args.inject)
    else:
        os.makedirs(os.path.dirname(args.out), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(build())
        print("wrote", args.out, len(build()), "chars")
