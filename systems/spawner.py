# 적 생성기.
# 1주차: 고정 간격으로 화면 가장자리에 추격형만 생성한다.
# (경과 시간에 따른 스폰 간격 감소와 적 종류 추가는 2주차에 구현)

import random

import config
import game_framework
import game_world
from objects.chaser import Chaser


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
        self.timer = 0.0

    def update(self):
        self.timer += game_framework.frame_time
        if self.timer < config.SPAWN_INTERVAL:
            return
        self.timer -= config.SPAWN_INTERVAL

        if len(game_world.objects_at(config.LAYER_ENEMY)) >= config.MAX_ENEMIES:
            return
        self.spawn()

    def spawn(self):
        x, y = random_edge_position()
        enemy = Chaser(x, y, self.target)
        game_world.add_object(enemy, config.LAYER_ENEMY)
        if self.on_spawn:
            self.on_spawn(enemy)
        return enemy
