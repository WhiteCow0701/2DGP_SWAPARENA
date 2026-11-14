# 플레이어: 8방향 이동, Idle / Run 상태, 스왑.
# (Hit / Dead 상태와 체력은 2주차에 추가)
#
# 스왑은 순간적으로 끝나는 동작이므로 별도 상태로 두지 않고,
# 어느 상태에서든 쿨타임만 충족하면 실행되는 행동으로 처리한다. (PRD 7-3)

import math

from pico2d import *

import config
import game_framework
import game_world
from state_machine import StateMachine, move_event, stop_event

# 방향키와 WASD를 (dx, dy)로 매핑
KEY_DIR = {
    SDLK_LEFT: (-1, 0), SDLK_a: (-1, 0),
    SDLK_RIGHT: (1, 0), SDLK_d: (1, 0),
    SDLK_UP: (0, 1), SDLK_w: (0, 1),
    SDLK_DOWN: (0, -1), SDLK_s: (0, -1),
}

SWAP_TRAIL_TIME = 0.15  # 스왑 경로 표시 시간(초)


class Idle:
    def __init__(self, player):
        self.player = player

    def enter(self, e):
        self.player.anim_time = 0.0

    def exit(self, e):
        pass

    def do(self):
        self.player.anim_time += game_framework.frame_time

    def draw(self):
        p = self.player
        # 대기 애니메이션 대용: 크기가 살짝 숨쉬듯 변한다.
        breathe = 2 * math.sin(p.anim_time * 4)
        p.draw_body(p.half + breathe)


class Run:
    def __init__(self, player):
        self.player = player

    def enter(self, e):
        self.player.anim_time = 0.0

    def exit(self, e):
        pass

    def do(self):
        p = self.player
        p.anim_time += game_framework.frame_time
        dx, dy = p.move_dir()
        length = math.hypot(dx, dy)
        if length > 0:
            dist = config.PLAYER_SPEED * game_framework.frame_time
            p.x += dx / length * dist
            p.y += dy / length * dist
        p.x = clamp(p.half, p.x, config.SCREEN_W - p.half)
        p.y = clamp(p.half, p.y, config.SCREEN_H - p.half)

    def draw(self):
        p = self.player
        p.draw_body(p.half)
        # 진행 방향 표시
        dx, dy = p.move_dir()
        length = math.hypot(dx, dy)
        if length > 0:
            ex = p.x + dx / length * (p.half + 10)
            ey = p.y + dy / length * (p.half + 10)
            draw_line(p.x, p.y, ex, ey, 255, 255, 255)


class Player:
    def __init__(self, x=config.SCREEN_W / 2, y=config.SCREEN_H / 2):
        self.x, self.y = x, y
        self.half = config.PLAYER_SIZE / 2
        self.anim_time = 0.0
        self.pressed = []  # 눌려 있는 방향키 (동시 입력 처리용)
        self.touched_enemy = False

        self.swap_cooldown = 0.0    # 남은 스왑 쿨타임(초). 0이면 사용 가능
        self.invincible = 0.0       # 남은 무적 시간(초)
        self.swap_trail = None      # (x1, y1, x2, y2, 남은 시간) - 스왑 경로 표시용

        self.IDLE = Idle(self)
        self.RUN = Run(self)
        self.state_machine = StateMachine(self.IDLE, {
            self.IDLE: {move_event: self.RUN},
            self.RUN: {stop_event: self.IDLE},
        })

    # ------------------------------------------------------------ 입력
    def move_dir(self):
        dx = sum(KEY_DIR[k][0] for k in self.pressed)
        dy = sum(KEY_DIR[k][1] for k in self.pressed)
        return dx, dy

    def handle_event(self, event):
        if event.type == SDL_KEYDOWN and event.key == SDLK_SPACE:
            self.try_swap()
            return

        if event.type == SDL_KEYDOWN and event.key in KEY_DIR:
            if event.key not in self.pressed:
                self.pressed.append(event.key)
        elif event.type == SDL_KEYUP and event.key in KEY_DIR:
            if event.key in self.pressed:
                self.pressed.remove(event.key)
        else:
            return

        # 반대 방향키를 동시에 누르면 이동량이 0이 되므로 정지로 본다.
        if self.move_dir() != (0, 0):
            self.state_machine.handle_state_event(('MOVE', None))
        else:
            self.state_machine.handle_state_event(('STOP', None))

    # ------------------------------------------------------------ 스왑
    def find_nearest_enemy(self):
        """화면 안의 적 중 중심점 사이 거리가 가장 가까운 적을 찾는다. 없으면 None."""
        nearest, best = None, float('inf')
        for enemy in game_world.objects_at(config.LAYER_ENEMY):
            if enemy.dead or not enemy.is_on_screen():
                continue
            d = (enemy.x - self.x) ** 2 + (enemy.y - self.y) ** 2
            if d < best:
                nearest, best = enemy, d
        return nearest

    def can_swap(self):
        return self.swap_cooldown <= 0

    def try_swap(self):
        """스왑에 성공하면 True. 쿨타임 중이거나 적이 없으면 아무 일도 일어나지 않는다."""
        if not self.can_swap():
            return False
        target = self.find_nearest_enemy()
        if target is None:
            return False  # 적이 없으면 쿨타임도 소모하지 않는다.

        self.swap_trail = (self.x, self.y, target.x, target.y, SWAP_TRAIL_TIME)
        self.x, self.y, target.x, target.y = target.x, target.y, self.x, self.y
        self.swap_cooldown = config.SWAP_COOLDOWN
        self.invincible = max(self.invincible, config.SWAP_INVINCIBLE_TIME)
        return True

    # ------------------------------------------------------------ 갱신 / 그리기
    def update(self):
        dt = game_framework.frame_time
        self.swap_cooldown = max(0.0, self.swap_cooldown - dt)
        self.invincible = max(0.0, self.invincible - dt)
        if self.swap_trail:
            x1, y1, x2, y2, t = self.swap_trail
            t -= dt
            self.swap_trail = (x1, y1, x2, y2, t) if t > 0 else None

        self.state_machine.update()

    def draw(self):
        if self.swap_trail:
            x1, y1, x2, y2, _ = self.swap_trail
            draw_line(x1, y1, x2, y2, 255, 230, 120)

        # 무적 중에는 깜빡임 표시
        if self.invincible <= 0 or int(self.invincible * 20) % 2 == 0:
            self.state_machine.draw()

        self.draw_cooldown_gauge()
        if game_world.show_bb:
            draw_rectangle(*self.get_bb())

    def draw_cooldown_gauge(self):
        """플레이어 아래에 스왑 쿨타임 게이지를 그린다. 가득 차면 사용 가능."""
        w, h = config.PLAYER_SIZE + 8, 4
        left, top = self.x - w / 2, self.y - self.half - 6
        ratio = 1.0 - self.swap_cooldown / config.SWAP_COOLDOWN
        draw_rectangle(left, top - h, left + w, top, 50, 50, 60, filled=True)
        color = (255, 220, 90) if self.can_swap() else (120, 160, 220)
        if ratio > 0:
            draw_rectangle(left, top - h, left + w * ratio, top, *color, filled=True)

    def draw_body(self, half, color=(80, 170, 255)):
        draw_rectangle(self.x - half, self.y - half, self.x + half, self.y + half, *color, filled=True)
        draw_rectangle(self.x - half, self.y - half, self.x + half, self.y + half, 230, 240, 255)

    def get_bb(self):
        return self.x - self.half, self.y - self.half, self.x + self.half, self.y + self.half

    def handle_collision(self, group, other):
        if group == 'player:enemy' and self.invincible <= 0:
            self.touched_enemy = True
