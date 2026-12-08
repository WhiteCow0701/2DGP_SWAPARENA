# 돌진형 (Dasher): 플레이어와 일정 거리까지 다가와 멈춰 조준한 뒤, 그 방향으로 빠르게 직선 돌진한다.
#
# 상태: Approach -> Aim -> Dash -> Recover -> Approach
#   Approach : 플레이어 쪽으로 이동. 거리 DASHER_AIM_RANGE 이하가 되면 Aim
#   Aim      : 정지, 조준선 표시. 조준 시작 시점의 플레이어 위치를 목표로 고정
#   Dash     : 고정된 방향으로 고속 직선 이동. 경로 위 적과 부딪히면 그 적에게 돌진 피해를 준다.
#              돌진 중에는 방향을 바꾸지 않고, 적과 부딪혀도 피해/넉백을 받지 않는다.
#   Recover  : 정지 후 다시 Approach
# 공통 상태: Knockback(적끼리 충돌), Launched(스왑 후 무리로 돌격)

import math

from pico2d import draw_line, draw_rectangle

import config
import game_framework
from objects.enemy import Enemy, Launched, launch_event
from state_machine import StateMachine, time_out
from systems import resource


def aim_event(e):
    return e[0] == 'AIM'


def knockback_event(e):
    return e[0] == 'KNOCKBACK'


def draw_diamond(x, y, half, color):
    """마름모 외곽선. (pico2d에 다각형 그리기가 없어 선 4개로 그린다)"""
    top, bottom, left, right = (x, y + half), (x, y - half), (x - half, y), (x + half, y)
    for (x1, y1), (x2, y2) in ((top, right), (right, bottom), (bottom, left), (left, top)):
        draw_line(x1, y1, x2, y2, *color)


class Approach:
    def __init__(self, enemy):
        self.enemy = enemy

    def enter(self, e):
        pass

    def exit(self, e):
        pass

    def do(self):
        en = self.enemy
        en.move_toward(en.target.x, en.target.y, en.speed)
        if en.distance_to_target() <= config.DASHER_AIM_RANGE and en.is_on_screen():
            en.state_machine.handle_state_event(('AIM', None))

    def draw(self):
        self.enemy.draw_body()


class Aim:
    def __init__(self, enemy):
        self.enemy = enemy
        self.timer = 0.0

    def enter(self, e):
        en = self.enemy
        self.timer = config.DASHER_AIM_TIME
        # 조준 시작 시점의 플레이어 위치로 방향을 고정한다.
        dx, dy = en.target.x - en.x, en.target.y - en.y
        dist = math.hypot(dx, dy)
        if dist < 1e-6:
            dx, dy, dist = 1.0, 0.0, 1.0
        en.dash_dx, en.dash_dy = dx / dist, dy / dist
        en.facing = resource.facing_from(dx, dy, en.facing)  # 멈춘 채로 돌진할 방향을 바라본다.

    def exit(self, e):
        pass

    def do(self):
        self.timer -= game_framework.frame_time
        if self.timer <= 0:
            self.enemy.state_machine.handle_state_event(('TIME_OUT', None))

    def draw(self):
        en = self.enemy
        # 조준이 진행될수록 조준선이 길어진다. 돌진 직전에는 빨갛게 깜빡인다.
        progress = 1.0 - max(0.0, self.timer) / config.DASHER_AIM_TIME
        length = config.DASHER_DASH_DISTANCE * progress
        warn = self.timer < 0.25 and int(self.timer * 30) % 2 == 0
        color = (255, 60, 60) if warn else (220, 140, 255)
        draw_line(en.x, en.y, en.x + en.dash_dx * length, en.y + en.dash_dy * length, *color)
        en.draw_body()


class Dash:
    def __init__(self, enemy):
        self.enemy = enemy
        self.left = 0.0

    def enter(self, e):
        self.left = config.DASHER_DASH_DISTANCE

    def exit(self, e):
        pass

    def do(self):
        en = self.enemy
        step = min(config.DASHER_DASH_SPEED * game_framework.frame_time, self.left)
        nx, ny = en.x + en.dash_dx * step, en.y + en.dash_dy * step
        en.x, en.y = nx, ny
        en.clamp_to_arena()
        self.left -= step
        hit_wall = (en.x, en.y) != (nx, ny)
        if self.left <= 0 or hit_wall:
            en.state_machine.handle_state_event(('TIME_OUT', None))

    def draw(self):
        en = self.enemy
        tail = en.half + 30
        draw_line(en.x - en.dash_dx * tail, en.y - en.dash_dy * tail, en.x, en.y, 220, 140, 255)
        en.draw_body((255, 120, 255))


class Recover:
    def __init__(self, enemy):
        self.enemy = enemy
        self.timer = 0.0

    def enter(self, e):
        self.timer = config.DASHER_RECOVER_TIME

    def exit(self, e):
        pass

    def do(self):
        self.timer -= game_framework.frame_time
        if self.timer <= 0:
            self.enemy.state_machine.handle_state_event(('TIME_OUT', None))

    def draw(self):
        self.enemy.draw_body((110, 70, 150), tint=(160, 140, 180))


class Knockback:
    def __init__(self, enemy):
        self.enemy = enemy

    def enter(self, e):
        pass

    def exit(self, e):
        pass

    def do(self):
        en = self.enemy
        if not en.apply_knockback():
            en.state_machine.handle_state_event(('TIME_OUT', None))

    def draw(self):
        self.enemy.draw_body((110, 50, 130), tint=(170, 120, 170))


class Dasher(Enemy):
    def __init__(self, x, y, target):
        super().__init__(x, y, target, config.DASHER_HP, config.DASHER_SPEED, config.DASHER_SIZE)
        self.dash_dx, self.dash_dy = 1.0, 0.0   # 고정된 돌진 방향 (단위 벡터)

        self.APPROACH = Approach(self)
        self.AIM = Aim(self)
        self.DASH = Dash(self)
        self.RECOVER = Recover(self)
        self.KNOCKBACK = Knockback(self)
        self.LAUNCHED = Launched(self)
        self.state_machine = StateMachine(self.APPROACH, {
            self.APPROACH: {aim_event: self.AIM, knockback_event: self.KNOCKBACK, launch_event: self.LAUNCHED},
            self.AIM: {time_out: self.DASH, knockback_event: self.KNOCKBACK, launch_event: self.LAUNCHED},
            # 돌진 중에는 방향을 바꾸지 않으므로 넉백되지 않는다. 스왑은 가능하다.
            self.DASH: {time_out: self.RECOVER, launch_event: self.LAUNCHED},
            self.RECOVER: {time_out: self.APPROACH, knockback_event: self.KNOCKBACK, launch_event: self.LAUNCHED},
            self.KNOCKBACK: {time_out: self.APPROACH, knockback_event: self.KNOCKBACK,
                             launch_event: self.LAUNCHED},
            self.LAUNCHED: {time_out: self.APPROACH, knockback_event: self.KNOCKBACK},
        })

    @property
    def is_dashing(self):
        return self.state_machine.cur_state is self.DASH

    def distance_to_target(self):
        return math.hypot(self.target.x - self.x, self.target.y - self.y)

    def collision_damage(self):
        # 돌진 중에 부딪힌 적은 더 큰 피해를 입는다.
        return config.DASHER_DASH_DAMAGE if self.is_dashing else config.ENEMY_COLLISION_DAMAGE

    def on_enemy_collision(self, other):
        # 돌진 중에는 피해와 넉백을 받지 않고 그대로 뚫고 지나간다. (상대만 피해를 입고 밀려난다)
        if self.is_dashing:
            return
        super().on_enemy_collision(other)

    def draw_body(self, color=(170, 90, 230), tint=None):
        if self.draw_sprite('dasher', tint):
            return
        h = self.half
        draw_rectangle(self.x - h * 0.75, self.y - h * 0.75, self.x + h * 0.75, self.y + h * 0.75,
                       *self.body_color(color), filled=True)
        draw_diamond(self.x, self.y, h, (235, 200, 255))
