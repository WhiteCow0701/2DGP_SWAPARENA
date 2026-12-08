# 플레이어: 8방향 이동, 스왑, 체력과 무적.
# 상태: Idle / Run / Hit / Dead
#
# 스왑은 순간적으로 끝나는 동작이므로 별도 상태로 두지 않고,
# 어느 상태에서든 쿨타임만 충족하면 실행되는 행동으로 처리한다. (PRD 7-3)

import math

from pico2d import *

import config
import game_framework
import game_world
from state_machine import StateMachine, move_event, stop_event, time_out
from objects.effect import Effect
from systems import resource


def hit_event(e):
    return e[0] == 'HIT'


def die_event(e):
    return e[0] == 'DIE'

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
        # 대기 애니메이션 대용: 숨쉬듯 살짝 움직인다. (이미지는 위아래로 1px, 임시 도형은 크기 변화)
        breathe = 2 * math.sin(p.anim_time * 4)
        p.draw_body(p.half + breathe, bob=round(breathe / 2))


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
        p.move()

    def draw(self):
        p = self.player
        if p.draw_body(p.half):
            return  # 이미지가 바라보는 방향으로 진행 방향을 알 수 있다.
        # 임시 도형일 때만 진행 방향 표시
        dx, dy = p.move_dir()
        length = math.hypot(dx, dy)
        if length > 0:
            ex = p.x + dx / length * (p.half + 10)
            ey = p.y + dy / length * (p.half + 10)
            draw_line(p.x, p.y, ex, ey, 255, 255, 255)


class Hit:
    """피격 직후. 무적이며 깜빡인다. 이동은 가능하다."""

    def __init__(self, player):
        self.player = player
        self.timer = 0.0

    def enter(self, e):
        self.timer = config.HIT_INVINCIBLE_TIME
        p = self.player
        p.invincible = max(p.invincible, config.HIT_INVINCIBLE_TIME)

    def exit(self, e):
        pass

    def do(self):
        p = self.player
        p.move()
        self.timer -= game_framework.frame_time
        if self.timer <= 0:
            p.state_machine.handle_state_event(('TIME_OUT', None))
            # 이동 키를 누르고 있었다면 바로 Run으로 이어간다.
            if p.move_dir() != (0, 0):
                p.state_machine.handle_state_event(('MOVE', None))

    def draw(self):
        p = self.player
        p.draw_body(p.half, (255, 110, 110), tint=(255, 120, 120))


class Dead:
    """입력을 무시하고 사망 연출(점점 작아짐) 후 게임오버로 넘어간다."""

    def __init__(self, player):
        self.player = player
        self.timer = 0.0

    def enter(self, e):
        self.timer = config.PLAYER_DEATH_TIME
        self.player.pressed.clear()
        self.player.swap_trail = None

    def exit(self, e):
        pass

    def do(self):
        self.timer -= game_framework.frame_time
        if self.timer <= 0:
            self.player.death_finished = True

    def draw(self):
        p = self.player
        ratio = max(0.0, self.timer / config.PLAYER_DEATH_TIME)
        if ratio > 0:
            p.draw_body(p.half * ratio, (120, 120, 140), tint=(140, 140, 160), scale=ratio)


class Player:
    def __init__(self, x=config.SCREEN_W / 2, y=config.SCREEN_H / 2):
        self.x, self.y = x, y
        self.half = config.PLAYER_SIZE / 2
        self.anim_time = 0.0
        self.facing = 'south'  # 스프라이트 방향 (마지막으로 이동한 방향)
        self.pressed = []  # 눌려 있는 방향키 (동시 입력 처리용)

        self.hp = config.PLAYER_HP
        self.death_finished = False  # 사망 연출이 끝나면 True -> play_mode가 게임오버로 전환

        self.swap_cooldown = 0.0    # 남은 스왑 쿨타임(초). 0이면 사용 가능
        self.invincible = 0.0       # 남은 무적 시간(초)
        self.swap_trail = None      # (x1, y1, x2, y2, 남은 시간) - 스왑 경로 표시용

        self.IDLE = Idle(self)
        self.RUN = Run(self)
        self.HIT = Hit(self)
        self.DEAD = Dead(self)
        self.state_machine = StateMachine(self.IDLE, {
            self.IDLE: {move_event: self.RUN, hit_event: self.HIT},
            self.RUN: {stop_event: self.IDLE, hit_event: self.HIT},
            self.HIT: {time_out: self.IDLE, die_event: self.DEAD},
            self.DEAD: {},
        })

    @property
    def is_dead(self):
        return self.state_machine.cur_state is self.DEAD

    # ------------------------------------------------------------ 입력
    def move_dir(self):
        dx = sum(KEY_DIR[k][0] for k in self.pressed)
        dy = sum(KEY_DIR[k][1] for k in self.pressed)
        return dx, dy

    def move(self):
        dx, dy = self.move_dir()
        length = math.hypot(dx, dy)
        if length > 0:
            self.facing = resource.facing_from(dx, dy, self.facing)
            dist = config.PLAYER_SPEED * game_framework.frame_time
            self.x += dx / length * dist
            self.y += dy / length * dist
        self.x = clamp(self.half, self.x, config.SCREEN_W - self.half)
        # 세로는 그림 높이 기준으로 막아 머리나 발이 화면 밖으로 잘리지 않게 한다.
        half_h = max(self.half, config.SPRITE_HALF_H)
        self.y = clamp(half_h, self.y, config.SCREEN_H - half_h)

    def sync_pressed_keys(self):
        """지금 실제로 눌려 있는 방향키로 pressed를 다시 맞춘다.

        일시정지 중에는 키를 떼거나 누른 이벤트가 플레이어에게 오지 않으므로, 다시 시작할 때 호출한다.
        """
        if self.is_dead:
            return
        state = SDL_GetKeyboardState(None)
        self.pressed = [k for k in KEY_DIR if state[SDL_GetScancodeFromKey(k)]]
        event = ('MOVE', None) if self.move_dir() != (0, 0) else ('STOP', None)
        self.state_machine.handle_state_event(event)

    def handle_event(self, event):
        if self.is_dead:
            return  # 사망 중에는 입력 무시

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
        if self.is_dead or not self.can_swap():
            return False
        target = self.find_nearest_enemy()
        if target is None:
            return False  # 적이 없으면 쿨타임도 소모하지 않는다.

        self.swap_trail = (self.x, self.y, target.x, target.y, SWAP_TRAIL_TIME)
        # 바뀌는 두 자리 모두에 순간이동 이펙트 (이펙트 기준점은 발밑)
        Effect.spawn('swap', self.x, self.y - config.SPRITE_FEET_OFFSET)
        Effect.spawn('swap', target.x, target.y - config.SPRITE_FEET_OFFSET)
        resource.play_sound('swap.wav', config.SWAP_SOUND_VOLUME)
        self.x, self.y, target.x, target.y = target.x, target.y, self.x, self.y
        self.swap_cooldown = config.SWAP_COOLDOWN
        self.invincible = max(self.invincible, config.SWAP_INVINCIBLE_TIME)
        # 스왑된 적은 근처의 가장 큰 적 무리 쪽으로 돌격한다.
        target.launch_to_crowd()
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

        # 무적 중에는 깜빡임 표시 (사망 연출은 깜빡이지 않음)
        if self.is_dead or self.invincible <= 0 or int(self.invincible * 20) % 2 == 0:
            self.state_machine.draw()

        if not self.is_dead:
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

    def draw_body(self, half, color=(80, 170, 255), tint=None, scale=1.0, bob=0):
        """플레이어 이미지를 그린다. 이미지가 있으면 True.

        이미지가 없으면 임시 도형(한 변 2 * half 사각형, color 색)으로 그리고 False를 돌려준다.
        tint는 이미지에 곱할 색, scale은 이미지 크기 배율, bob은 이미지를 위아래로 옮길 픽셀 수.
        """
        size = config.PLAYER_DRAW_SIZE * scale
        if resource.draw_sprite('player', self.facing, self.x, self.y + bob, size, tint):
            return True
        draw_rectangle(self.x - half, self.y - half, self.x + half, self.y + half, *color, filled=True)
        draw_rectangle(self.x - half, self.y - half, self.x + half, self.y + half, 230, 240, 255)
        return False

    def get_bb(self):
        return self.x - self.half, self.y - self.half, self.x + self.half, self.y + self.half

    # ------------------------------------------------------------ 피해
    def take_hit(self, amount=1):
        """피해를 입으면 True. 무적 중이거나 이미 사망했으면 무시한다."""
        if self.is_dead or self.invincible > 0:
            return False
        self.hp = max(0, self.hp - amount)
        Effect.spawn('hit', self.x, self.y)
        self.state_machine.handle_state_event(('HIT', None))
        if self.hp <= 0:
            self.state_machine.handle_state_event(('DIE', None))
        return True

    def handle_collision(self, group, other):
        if group == 'player:enemy':
            self.take_hit(1)
