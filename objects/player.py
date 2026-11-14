# 플레이어: 8방향 이동, Idle / Run 상태.
# (Hit / Dead 상태와 체력은 2주차에 추가)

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

    # ------------------------------------------------------------ 갱신 / 그리기
    def update(self):
        self.state_machine.update()

    def draw(self):
        self.state_machine.draw()
        if game_world.show_bb:
            draw_rectangle(*self.get_bb())

    def draw_body(self, half, color=(80, 170, 255)):
        draw_rectangle(self.x - half, self.y - half, self.x + half, self.y + half, *color, filled=True)
        draw_rectangle(self.x - half, self.y - half, self.x + half, self.y + half, 230, 240, 255)

    def get_bb(self):
        return self.x - self.half, self.y - self.half, self.x + self.half, self.y + self.half

    def handle_collision(self, group, other):
        if group == 'player:enemy':
            self.touched_enemy = True
