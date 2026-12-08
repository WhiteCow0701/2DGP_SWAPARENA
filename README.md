# 2DGP_SWAPARENA

탑다운 아레나 서바이벌. 공격 버튼 없이, 가장 가까운 적과 위치를 바꾸는 '스왑'으로 적이 적을 쓰러뜨리게 만드는 게임.
자세한 기획은 [PRD.md](PRD.md) 참고.

![타이틀 화면](docs/screenshots/title.png)

![플레이 화면: 폭발형을 적 무리로 보내 연쇄 폭발](docs/screenshots/play.png)

![게임오버 화면](docs/screenshots/gameover.png)

## 실행 방법

### 실행 파일 (파이썬 설치 불필요, Windows)

`SWAP_ARENA.zip`의 압축을 풀고 `SWAP_ARENA/SWAP_ARENA.exe`를 실행한다.
`resource/` 폴더는 exe와 같은 폴더에 있어야 하며, 최고 점수는 같은 폴더의 `data/highscore.json`에 저장된다.

### 소스로 실행

```
pip install -r requirements.txt
python main.py
```

Python 3.13, pico2d 1.5.1에서 확인했다.

## 조작법

| 입력             | 동작                                     |
| ---------------- | ---------------------------------------- |
| 방향키 / W A S D | 8방향 이동                               |
| Space            | 스왑 (가장 가까운 적과 위치 교환, 쿨타임 3초) |
| Enter / Space    | 타이틀, 게임오버 화면에서 시작 / 재시작  |
| T                | 게임오버 화면에서 타이틀로               |
| F1               | 바운딩 박스 표시 토글 (디버그)           |
| ESC              | 플레이 중: 일시정지 메뉴 (계속하기 / 다시 시작 / 타이틀로 / 게임 종료)<br>타이틀, 게임오버 화면: 게임 종료 |
| 방향키 위/아래   | 일시정지 메뉴에서 항목 선택 (Enter / Space로 결정, ESC로 바로 계속하기) |

## 점수

| 항목      | 점수                                       |
| --------- | ------------------------------------------ |
| 생존      | 1초당 10점                                 |
| 적 처치   | 1마리당 100점                              |
| 연쇄 보너스 | 연쇄 폭발로 처치한 적 1마리당 50점 추가  |

최고 점수는 `data/highscore.json`에 저장되며, 타이틀과 게임오버 화면에 표시된다.

## 적

| 이름   | 모습                              | 특징                                                    |
| ------ | --------------------------------- | ------------------------------------------------------- |
| 추격형 | 빨간 외눈 전투 드로이드           | 플레이어를 향해 직선 이동                               |
| 폭발형 | 폭탄을 등에 멘 주황색 자폭 로봇   | 터지면 주변 적에게 큰 피해, 다른 폭발형을 연쇄 폭발     |
| 돌진형 | 어깨 갑옷이 두꺼운 보라색 돌격병  | 멈춰서 조준선을 보인 뒤 직선 돌진, 경로 위 적에게 피해 |

## 그래픽

캐릭터, 배경, 이펙트, 타이틀 이미지는 모두 AI 픽셀아트 생성 도구 [PixelLab](https://www.pixellab.ai)으로 만들었다.
스타일을 맞추기 위해 모든 캐릭터를 같은 설정(48x48, 위에서 내려다보는 시점, 검은 외곽선)으로 생성했다.

| 리소스 | 위치 | 내용 |
| ------ | ---- | ---- |
| 캐릭터 | `resource/image/<player, chaser, bomber, dasher>/` | 8방향 이미지 (`south.png`, `north-east.png` 등). 이동 방향을 바라본다 |
| 배경 | `resource/image/background/` | 32px 타일셋(`tileset.png`, `tileset.json`)과 이를 이어 붙인 `arena.png` |
| 이펙트 | `resource/image/effect/` | 폭발, 스왑, 피격 스프라이트 시트 (PNG + Aseprite 형식 JSON) |
| 타이틀 | `resource/image/title/key_art.png` | 320x180 키 아트 (4배로 그림) |

- 이미지 그리기 크기와 판정용 바운딩 박스 크기는 `config.py`에서 따로 관리한다. (`*_DRAW_SIZE`, `*_SIZE`)
- 이미지 파일이 없으면 기존 임시 도형으로 그린다.

## 코드 구조

```
main.py              진입점 (창을 열고 타이틀 모드부터 실행)
config.py            모든 수치(크기, 속도, 체력, 점수, 스폰 간격 등)와 리소스 경로
game_framework.py    모드 전환(change / push / pop)과 메인 루프, frame_time
game_world.py        레이어별 오브젝트 관리, 충돌 그룹 등록과 검사
state_machine.py     상태 패턴 공용 클래스
modes/               title, play, pause(일시정지 메뉴), gameover
objects/             player, enemy(공통) + chaser / bomber / dasher, explosion, effect, background, floating_text
systems/             collision(AABB), spawner(시간 기반 적 생성), score(점수, 최고 점수), hud, resource(이미지, 소리, 폰트)
tools/               배경, 효과음, 밸런스 봇, 실행 파일 빌드 스크립트
```

## 개발용 도구

| 명령 | 내용 |
| ---- | ---- |
| `python tools/make_background.py` | 타일셋으로 `arena.png`를 다시 만든다. 무늬 배치는 스크립트의 `is_upper()`에서 바꾼다 |
| `python tools/balance_bot.py --games 48` | 화면 없이 자동 플레이 봇을 돌려 평균 생존 시간, 처치 수, 점수를 출력한다 (밸런스 비교용) |
| `python tools/balance_bot.py --set DASHER_SIZE=34` | `config.py` 값을 바꿔 가며 비교한다 (`--set`은 여러 번 사용 가능) |
| `python tools/make_swap_sound.py` | 스왑 효과음 `resource/sound/swap.wav`를 다시 만든다. 소리 모양은 스크립트 위쪽 수치로 바꾼다 |
| `python tools/build_exe.py` | 제출용 실행 파일을 만든다. 결과는 `dist/SWAP_ARENA/`와 압축 파일 `dist/SWAP_ARENA.zip` (`pip install pyinstaller` 필요) |
