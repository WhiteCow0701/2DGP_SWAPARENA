# 점수 계산. (PRD 4-4)
#
#   생존   : 1초당 SCORE_PER_SECOND 점
#   처치   : 적 1마리당 SCORE_KILL 점
#   연쇄   : 연쇄 폭발(chain >= 1)로 처치한 적 1마리당 SCORE_CHAIN_BONUS 점 추가
#
# 플레이 중인 점수는 모듈 변수 current 하나로 관리한다.
# (적이 죽을 때 어디서든 on_enemy_killed를 부를 수 있도록. 플레이 중이 아니면 None)
#
# 최고 점수는 data/highscore.json에 {"high_score": 정수} 형태로 저장한다.

import json
import os

import config
from objects.floating_text import FloatingText

current = None


class Score:
    def __init__(self):
        self.survive_time = 0.0   # 점수에 반영된 생존 시간(초)
        self.kill_points = 0
        self.kills = 0
        self.chain_kills = 0

    @property
    def survive_points(self):
        return int(self.survive_time * config.SCORE_PER_SECOND)

    @property
    def total(self):
        return self.survive_points + self.kill_points

    def update(self, dt):
        self.survive_time += dt

    def add_kill(self, chain_kill):
        points = config.SCORE_KILL
        self.kills += 1
        if chain_kill:
            points += config.SCORE_CHAIN_BONUS
            self.chain_kills += 1
        self.kill_points += points
        return points


# ---------------------------------------------------------------- 최고 점수 저장 / 불러오기
def load_high_score():
    """저장된 최고 점수. 파일이 없거나 손상되었으면 0."""
    try:
        with open(config.HIGHSCORE_PATH, encoding='utf-8') as f:
            return max(0, int(json.load(f).get('high_score', 0)))
    except (OSError, ValueError, TypeError, AttributeError):
        return 0


def save_high_score(value):
    """최고 점수를 저장한다. 저장에 실패해도 게임은 계속 진행한다."""
    try:
        os.makedirs(os.path.dirname(config.HIGHSCORE_PATH), exist_ok=True)
        tmp = config.HIGHSCORE_PATH + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump({'high_score': int(value)}, f)
        os.replace(tmp, config.HIGHSCORE_PATH)   # 쓰는 도중 꺼져도 기존 파일이 깨지지 않도록
    except OSError as e:
        print(f'[score] 최고 점수를 저장하지 못했습니다: {e!r}')


def submit(final_score):
    """게임이 끝났을 때 호출. (최고 점수, 신기록 여부)를 돌려주고 신기록이면 저장한다."""
    best = load_high_score()
    if final_score > best:
        save_high_score(final_score)
        return final_score, True
    return best, False


# ---------------------------------------------------------------- 플레이 중 점수
def start():
    """새 게임의 점수를 시작한다."""
    global current
    current = Score()
    return current


def on_enemy_killed(enemy):
    """적이 죽었을 때 점수를 더하고, 그 자리에 획득 점수를 띄운다."""
    if current is None:
        return
    chain = enemy.last_hit_chain
    chain_kill = chain is not None and chain >= 1
    points = current.add_kill(chain_kill)
    color = (255, 200, 80) if chain_kill else (230, 230, 240)
    FloatingText.spawn(enemy.x, enemy.y + 20, f'+{points}', color, 0.6, 18)
