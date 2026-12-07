# BEAT RAIN

브라우저에서 바로 하는 4KEY / 6KEY 낙하형 리듬게임이에요. 설치 없이 링크만 열면 PC 키보드나 폰 터치로 할 수 있어요.

## 플레이 방법

| 동작 | PC | 폰 |
| --- | --- | --- |
| 4KEY 레인 | `D` `F` `J` `K` | 레인 터치 |
| 6KEY 레인 | `S` `D` `F` `J` `K` `L` | 레인 터치 |
| 노트 속도 −/+ | `1` / `2` | 일시정지 메뉴 |
| 음악 볼륨 −/+ | `3` / `4` | 일시정지 메뉴 |
| 일시정지 | `Esc` | 오른쪽 위 버튼 |

곡 선택 화면에서는 `↑` `↓`로 곡, `←` `→`로 난이도, `Tab`으로 4KEY/6KEY, `Enter`로 시작해요. 레인 키는 설정에서 바꿀 수 있어요.

## 기능

- 4KEY / 6KEY, 곡마다 EASY · NORMAL · HARD 채보, 롱노트
- 판정 PERFECT(±45ms) · GREAT(±90ms) · GOOD(±135ms) · MISS, FAST/SLOW 표시
- 100만 점 만점 점수, S+부터 D까지 랭크, FULL COMBO / ALL PERFECT
- 결과 화면 타이밍 분포 그래프와 싱크 보정 추천
- 자동 싱크 측정 (박자 소리에 맞춰 치면 보정값 계산)
- 타격음 4종 (끄기 · 클릭 · 드럼 · 박수), 음악과 타격음 볼륨 따로 조절
- 키 바꾸기, 노트 속도, 판정선 높이, 화면 흔들림·번쩍임 끄기
- 내 mp3 불러오기: BPM을 찾아서 채보를 자동으로 만들어요 (내 기기에서만 재생)
- 기록과 설정은 브라우저에 저장돼요

## 폴더 구조

```
index.html        게임 전체 (HTML · CSS · JavaScript 한 파일)
songs.json        곡 정보와 채보 (4KEY/6KEY × EASY/NORMAL/HARD)
songs/            기본 곡 음원 (mp3)
jackets/          곡 재킷 그림 (webp)
tools/compose.py  기본 곡 3개를 작곡하고 채보를 만드는 스크립트
```

채보 한 줄은 `[노트 시각(초), 레인 번호, 롱노트 길이(초)]` 형식이에요.

## 로컬에서 실행

`index.html`이 `songs.json`과 음원을 불러오기 때문에 파일을 더블클릭하면 안 되고, 간단한 서버로 열어야 해요.

```bash
python -m http.server 8000
# 브라우저에서 http://localhost:8000 열기
```

## 배포

빌드 과정이 없는 정적 사이트라서 폴더를 그대로 올리면 돼요.

- **Netlify**: 저장소를 연결하고 Publish directory를 `/`로 두면 끝이에요.
- **GitHub Pages**: Settings → Pages → Branch를 `main` / `/ (root)`로 설정하세요.

## 곡과 그림 다시 만들기

기본 곡 3개는 `tools/compose.py`가 코드로 작곡한 오리지널 곡이에요. 채보는 작곡할 때 나온 음표 기록에서 바로 뽑아서 박자가 정확히 맞아요.

```bash
pip install numpy scipy
python tools/compose.py   # ffmpeg 필요
```

## 저작권

- 기본 곡 3개 (Neon Run · Sakura Drift · Overclock): Claude가 이 프로젝트를 위해 코드로 만든 오리지널 곡
- 재킷 그림 3장: v0로 생성
- 상업 음원은 저장소에 넣지 마세요. 개인적으로 좋아하는 곡은 게임 안의 "내 mp3 불러오기"로 하면 그 기기에서만 재생돼요.

## 다음 계획

- 친구와 실시간 대결 모드 (방 코드로 연결, 서로 점수 실시간 표시)
