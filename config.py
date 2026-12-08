# 게임 전반에서 사용하는 수치 모음.
# PRD에서 "초안 값"으로 표시된 값들은 플레이 테스트를 거쳐 이 파일에서 조정한다.

import os
import sys

# 리소스(resource/)와 최고 점수(data/)를 찾는 기준 폴더.
# 실행 파일(SWAP_ARENA.exe)로 묶었을 때는 exe가 있는 폴더, 아니면 이 파일이 있는 프로젝트 루트.
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- 화면
SCREEN_W = 1280
SCREEN_H = 720
WINDOW_TITLE = 'SWAP ARENA'
FRAME_TIME_MAX = 0.05  # 창 이동 등으로 프레임이 크게 밀렸을 때 한 번에 진행할 최대 시간(초)

# ---------------------------------------------------------------- 레이어 (그리기 순서)
LAYER_BACKGROUND = 0
LAYER_ENEMY = 1
LAYER_PLAYER = 2
LAYER_EFFECT = 3
LAYER_COUNT = 4

# ---------------------------------------------------------------- 플레이어
PLAYER_SIZE = 28            # 바운딩 박스 한 변 길이(px) (4주차: 32 -> 28, 그림 폭(약 24~30px)에 맞추고 피격 판정을 조금 너그럽게)
PLAYER_SPEED = 260          # px/s
PLAYER_HP = 3               # (초안 값)
HIT_INVINCIBLE_TIME = 1.2   # 피격 후 무적 시간(초) (1차 조정: 1.0 -> 1.2, 무리에 닿았을 때 연속 피격 완화)
PLAYER_DEATH_TIME = 1.0     # 사망 연출 시간(초)

# ---------------------------------------------------------------- 스왑
SWAP_COOLDOWN = 3.0         # 초
SWAP_INVINCIBLE_TIME = 0.3  # 스왑 직후 무적 시간 (초안 값)
# 스왑 돌격: 스왑된 적은 근처에서 가장 큰 적 무리 쪽으로 빠르게 날아간다. (초안 값)
LAUNCH_SPEED = 650              # 돌격 속도 px/s
LAUNCH_SEARCH_RADIUS = 450      # 스왑된 적 기준으로 이 거리 안의 적들 중에서 무리를 찾는다(px)
CROWD_RADIUS = 120              # 한 무리로 보는 반경(px)
LAUNCHED_BOMBER_IGNITE = True   # 돌격한 폭발형은 무리에 도착하면 부딪히지 않아도 점화

# ---------------------------------------------------------------- 추격형 (Chaser)
CHASER_SIZE = 30            # (4주차: 28 -> 30, 그림 크기에 맞춤)
CHASER_SPEED = 110          # px/s (초안 값)
CHASER_HP = 2               # (초안 값)

# ---------------------------------------------------------------- 폭발형 (Bomber)
BOMBER_SIZE = 32            # (4주차: 30 -> 32, 등에 멘 폭탄까지 포함)
BOMBER_SPEED = 75           # 추격형보다 느리게 (초안 값)
BOMBER_HP = 1               # (초안 값)
BOMBER_FUSE_TIME = 0.1      # 점화 후 폭발까지 시간(초) (초안 값)

# ---------------------------------------------------------------- 돌진형 (Dasher)
DASHER_SIZE = 34            # (4주차: 30 -> 34, 어깨 갑옷이 넓은 덩치에 맞춤)
DASHER_SPEED = 90           # 접근 속도 px/s (초안 값)
DASHER_HP = 3               # (초안 값)
DASHER_AIM_RANGE = 200      # 플레이어와 이 거리 이하가 되면 조준 시작(px) (초안 값)
DASHER_AIM_TIME = 0.8       # 조준 시간(초) (초안 값)
DASHER_DASH_SPEED = 620     # 돌진 속도 px/s
DASHER_DASH_DISTANCE = 360  # 한 번에 돌진하는 거리(px)
DASHER_RECOVER_TIME = 1.0   # 돌진 후 회복 시간(초) (초안 값)
DASHER_DASH_DAMAGE = 2      # 돌진 중인 돌진형과 부딪힌 적이 입는 피해

# ---------------------------------------------------------------- 폭발 (Explosion)
EXPLOSION_RANGE = 90            # 폭발 중심에서 사각형 범위 반경(px) (1차 조정: 80 -> 90, 연쇄가 더 자주 일어나도록)
EXPLOSION_DAMAGE_ENEMY = 3      # (초안 값)
EXPLOSION_DAMAGE_PLAYER = 1     # (초안 값)
EXPLOSION_TIME = 0.35           # 폭발 연출이 남아 있는 시간(초). 피해 판정은 생성 프레임에 한 번만
CHAIN_DELAY = 0.1               # 폭발에 휘말린 폭발형이 터지기까지의 지연(초) (초안 값, 연쇄가 눈에 보이도록)
CHAIN_TEXT_TIME = 0.8           # 'CHAIN xN' 표시 시간(초)

# ---------------------------------------------------------------- 적 공통: 적끼리 충돌
ENEMY_COLLISION_DAMAGE = 1      # 적끼리 부딪혔을 때 피해량 (초안 값)
ENEMY_COLLISION_IMMUNE = 0.5    # 충돌 후 충돌 피해 면역 시간(초) (초안 값)
KNOCKBACK_SPEED = 320           # 넉백 초기 속도 px/s (초안 값)
KNOCKBACK_TIME = 0.2            # 넉백 지속 시간(초) (초안 값)
HIT_FLASH_TIME = 0.1            # 피해를 입었을 때 하얗게 번쩍이는 시간(초)

# ---------------------------------------------------------------- 스폰 (PRD 4-5, 모두 초안 값)
# (시작 시간(초), 스폰 간격(초), 등장 적 종류[, 이 구간 전용 등장 비율])
# 전용 등장 비율이 없으면 아래 SPAWN_WEIGHTS를 쓴다.
# 2차 조정: 초반(0~30초)에도 폭발형이 조금씩 나오도록 추가 (약 20%, 30초 동안 평균 3마리 정도)
SPAWN_TABLE = [
    (0,  2.0, ('chaser', 'bomber'), {'chaser': 8, 'bomber': 2}),
    (30, 1.6, ('chaser', 'bomber')),
    (60, 1.2, ('chaser', 'bomber', 'dasher')),
]
SPAWN_LATE_START = 120      # 이 시간 이후부터 스폰 간격이 계속 줄어든다
SPAWN_LATE_STEP_TIME = 30   # 몇 초마다
SPAWN_LATE_STEP = 0.1       # 몇 초씩 줄일지
SPAWN_INTERVAL_MIN = 0.5    # 최소 스폰 간격
# 등장 비율 (추격형이 대부분). 1차 조정: 폭발형 2 -> 3, 추격형 6 -> 5 (스왑으로 폭발을 노릴 기회 증가)
SPAWN_WEIGHTS = {'chaser': 5, 'bomber': 3, 'dasher': 2}

SPAWN_MARGIN = 20           # 화면 가장자리에서 안쪽으로 떨어진 거리(px)
SPAWN_SAFE_DISTANCE = 160   # 플레이어와 이 거리 안쪽에는 생성하지 않는다(px)
MAX_ENEMIES = 40            # 동시 존재 가능한 적 수 상한

# ---------------------------------------------------------------- 점수 (PRD 4-4, 초안 값)
SCORE_PER_SECOND = 10       # 생존 1초당
SCORE_KILL = 100            # 적 처치 1마리당
SCORE_CHAIN_BONUS = 50      # 연쇄 폭발로 처치한 적 1마리당 추가

# ---------------------------------------------------------------- 리소스
FONT_DIR = os.path.join(BASE_DIR, 'resource', 'font')
SOUND_DIR = os.path.join(BASE_DIR, 'resource', 'sound')
IMAGE_DIR = os.path.join(BASE_DIR, 'resource', 'image')
# 스프라이트를 그리는 크기(px). 판정용 바운딩 박스(*_SIZE)와는 따로 관리한다.
# PixelLab으로 만든 48x48 이미지를 확대 없이 그대로 그려 픽셀이 뭉개지지 않게 한다.
PLAYER_DRAW_SIZE = 48
ENEMY_DRAW_SIZE = 48
SPRITE_FEET_OFFSET = 20  # 스프라이트 중심에서 발밑까지의 거리(px). 발밑 기준 이펙트 위치에 쓴다.
SPRITE_HALF_H = 22       # 그림의 세로 절반(px). 화면 위아래 끝에서 그림이 잘리지 않도록 이동 범위를 막는 데 쓴다.
BACKGROUND_TINT = (150, 150, 170)  # 배경 이미지에 곱할 색. 낮출수록 배경이 어두워져 캐릭터가 잘 보인다.
TITLE_ART_TINT = (170, 170, 185)   # 타이틀 키 아트에 곱할 색 (글자가 잘 읽히도록 살짝 어둡게)
GAMEOVER_BG_TINT = (90, 55, 65)    # 게임오버 화면 배경(아레나 이미지)에 곱할 색 (붉고 어둡게)
PAUSE_DIM = (8, 10, 18, 170)   # 일시정지 중 게임 화면을 덮는 색 (r, g, b, 불투명도 0~255)
HIGHSCORE_PATH = os.path.join(BASE_DIR, 'data', 'highscore.json')
EXPLOSION_SOUND_VOLUME = 110  # 0 ~ 128
SWAP_SOUND_VOLUME = 80        # 0 ~ 128 (tools/make_swap_sound.py로 만든 순간이동 효과음)
