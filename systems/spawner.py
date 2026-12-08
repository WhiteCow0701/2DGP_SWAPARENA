# 시간 기반 적 생성기. (PRD 4-5)
#
# 경과 시간에 따라 스폰 간격이 짧아지고 등장하는 적 종류가 늘어난다.
#   0 ~ 30초    : 2.0초 간격, 추격형 + 폭발형 조금 (약 20%)
#   30 ~ 60초   : 1.6초 간격, 추격형 + 폭발형
#   60 ~ 120초  : 1.2초 간격, 추격형 + 폭발형 + 돌진형
#   120초 이후  : 30초마다 0.1초씩 감소, 최소 0.5초
# 수치는 모두 config.py에서 조정한다.

import math
import random

import config
import game_framework
import game_world
from objects.bomber import Bomber
from objects.chaser import Chaser
from objects.dasher import Dasher

# 적 종류 이름 -> 클래스. 여기에 없는 종류는 스폰 후보에서 빠진다.
ENEMY_CLASSES = {
    'chaser': Chaser,
    'bomber': Bomber,
    'dasher': Dasher,
}


def current_stage(t):
    """경과 시간 t(초)에 해당하는 SPAWN_TABLE 항목."""
    stage = config.SPAWN_TABLE[0]
    for entry in config.SPAWN_TABLE:
        if t >= entry[0]:
            stage = entry
    return stage


def spawn_interval(t):
    """경과 시간 t(초)에서의 스폰 간격."""
    interval = current_stage(t)[1]
    if t >= config.SPAWN_LATE_START:
        steps = int((t - config.SPAWN_LATE_START) // config.SPAWN_LATE_STEP_TIME)
        interval -= steps * config.SPAWN_LATE_STEP
    return max(config.SPAWN_INTERVAL_MIN, interval)


def enemy_kinds(t):
    """경과 시간 t(초)에 등장할 수 있는 적 종류 중 구현된 것들."""
    return [k for k in current_stage(t)[2] if k in ENEMY_CLASSES]


def enemy_weights(t, kinds):
    """경과 시간 t(초)에서 각 적 종류의 등장 비율. 구간 전용 비율이 있으면 그것을 쓴다."""
    stage = current_stage(t)
    table = stage[3] if len(stage) > 3 else config.SPAWN_WEIGHTS
    return [table.get(k, 1) for k in kinds]


def random_edge_position():
    """화면 네 변 중 하나를 골라 그 변 위의 무작위 위치를 돌려준다."""
    m = config.SPAWN_MARGIN
    side = random.choice(('left', 'right', 'bottom', 'top'))
    if side == 'left':
        return m, random.uniform(m, config.SCREEN_H - m)
    if side == 'right':
        return config.SCREEN_W - m, random.uniform(m, config.SCREEN_H - m)
    if side == 'bottom':
        return random.uniform(m, config.SCREEN_W - m), m
    return random.uniform(m, config.SCREEN_W - m), config.SCREEN_H - m


class Spawner:
    def __init__(self, target, on_spawn=None):
        self.target = target
        self.on_spawn = on_spawn      # 생성된 적을 충돌 그룹 등에 등록하기 위한 콜백
        self.elapsed = 0.0
        self.timer = 0.0

    def update(self):
        dt = game_framework.frame_time
        self.elapsed += dt
        self.timer += dt

        interval = spawn_interval(self.elapsed)
        if self.timer < interval:
            return
        self.timer -= interval

        if len(game_world.objects_at(config.LAYER_ENEMY)) >= config.MAX_ENEMIES:
            return
        kinds = enemy_kinds(self.elapsed)
        weights = enemy_weights(self.elapsed, kinds)
        self.spawn(random.choices(kinds, weights)[0])

    def safe_edge_position(self):
        """플레이어 바로 옆에 생기지 않도록 몇 번 다시 뽑는다."""
        for _ in range(10):
            x, y = random_edge_position()
            if math.hypot(x - self.target.x, y - self.target.y) >= config.SPAWN_SAFE_DISTANCE:
                return x, y
        return x, y

    def spawn(self, kind='chaser'):
        x, y = self.safe_edge_position()
        enemy = ENEMY_CLASSES[kind](x, y, self.target)
        game_world.add_object(enemy, config.LAYER_ENEMY)
        if self.on_spawn:
            self.on_spawn(enemy)
        return enemy
