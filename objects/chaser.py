# 추격형 (Chaser): 항상 플레이어를 향해 일정 속도로 직선 이동한다.
# (Knockback 상태는 2주차 적끼리 충돌 피해와 함께 추가)

from pico2d import draw_circle

import config
from objects.enemy import Enemy
from state_machine import StateMachine


class Chase:
    def __init__(self, enemy):
        self.enemy = enemy

    def enter(self, e):
        pass

    def exit(self, e):
        pass

    def do(self):
        en = self.enemy
        en.move_toward(en.target.x, en.target.y, en.speed)

    def draw(self):
        en = self.enemy
        draw_circle(en.x, en.y, int(en.half), 230, 70, 70, filled=True)
        draw_circle(en.x, en.y, int(en.half), 255, 170, 170)


class Chaser(Enemy):
    def __init__(self, x, y, target):
        super().__init__(x, y, target, config.CHASER_HP, config.CHASER_SPEED, config.CHASER_SIZE)
        self.CHASE = Chase(self)
        self.state_machine = StateMachine(self.CHASE, {
            self.CHASE: {},
        })
