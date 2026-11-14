# 모든 적의 기본 클래스.
# 위치, 체력, 속도, 바운딩 박스, 피해 처리를 공통으로 담당한다.
# (적끼리 충돌 피해 면역 타이머와 넉백은 2주차에 추가)

import math

from pico2d import draw_rectangle

import config
import game_framework
import game_world


class Enemy:
    def __init__(self, x, y, target, hp, speed, size):
        self.x, self.y = x, y
        self.target = target          # 추격 대상 (플레이어)
        self.hp = hp
        self.speed = speed
        self.half = size / 2
        self.dead = False
        self.state_machine = None     # 하위 클래스에서 생성

    # ------------------------------------------------------------ 공통 동작
    def move_toward(self, tx, ty, speed):
        dx, dy = tx - self.x, ty - self.y
        dist = math.hypot(dx, dy)
        if dist < 1e-6:
            return
        step = min(speed * game_framework.frame_time, dist)
        self.x += dx / dist * step
        self.y += dy / dist * step

    def take_damage(self, amount):
        if self.dead:
            return
        self.hp -= amount
        if self.hp <= 0:
            self.die()

    def die(self):
        self.dead = True
        game_world.remove_object(self)

    def is_on_screen(self):
        return 0 <= self.x <= config.SCREEN_W and 0 <= self.y <= config.SCREEN_H

    # ------------------------------------------------------------ 게임 루프
    def update(self):
        self.state_machine.update()

    def draw(self):
        self.state_machine.draw()
        if game_world.show_bb:
            draw_rectangle(*self.get_bb())

    def get_bb(self):
        return self.x - self.half, self.y - self.half, self.x + self.half, self.y + self.half

    def handle_collision(self, group, other):
        # 'enemy:enemy' 충돌 피해와 넉백은 2주차에 구현
        pass
