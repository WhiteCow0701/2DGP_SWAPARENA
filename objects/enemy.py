# 모든 적의 기본 클래스.
# 위치, 체력, 속도, 충돌 피해 면역 타이머, 넉백, 바운딩 박스, 피해 처리를 공통으로 담당한다.

import math
import random

from pico2d import draw_rectangle, clamp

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

        self.collision_immune = 0.0   # 남은 적끼리 충돌 피해 면역 시간(초)
        self.hit_flash = 0.0          # 남은 피격 번쩍임 시간(초)
        self.kb_vx = self.kb_vy = 0.0 # 넉백 속도
        self.kb_time = 0.0            # 남은 넉백 시간(초)
        self.last_hit_chain = None    # 마지막으로 맞은 폭발의 연쇄 단계 (None이면 폭발 외 피해)

    # ------------------------------------------------------------ 이동
    def move_toward(self, tx, ty, speed):
        dx, dy = tx - self.x, ty - self.y
        dist = math.hypot(dx, dy)
        if dist < 1e-6:
            return
        step = min(speed * game_framework.frame_time, dist)
        self.x += dx / dist * step
        self.y += dy / dist * step

    def clamp_to_arena(self):
        self.x = clamp(self.half, self.x, config.SCREEN_W - self.half)
        self.y = clamp(self.half, self.y, config.SCREEN_H - self.half)

    # ------------------------------------------------------------ 넉백
    def start_knockback(self, from_x, from_y):
        """(from_x, from_y)의 반대 방향으로 밀려난다. 넉백 상태가 있는 적만 상태가 바뀐다."""
        dx, dy = self.x - from_x, self.y - from_y
        dist = math.hypot(dx, dy)
        if dist < 1e-6:  # 중심이 완전히 겹치면 무작위 방향
            angle = random.uniform(0, 2 * math.pi)
            dx, dy, dist = math.cos(angle), math.sin(angle), 1.0
        self.kb_vx = dx / dist * config.KNOCKBACK_SPEED
        self.kb_vy = dy / dist * config.KNOCKBACK_SPEED
        self.kb_time = config.KNOCKBACK_TIME
        self.state_machine.handle_state_event(('KNOCKBACK', None))

    def apply_knockback(self):
        """넉백 속도로 이동한다. 시간이 갈수록 감속한다. 넉백이 끝나면 False."""
        dt = game_framework.frame_time
        ratio = self.kb_time / config.KNOCKBACK_TIME  # 1 -> 0 으로 감속
        self.x += self.kb_vx * ratio * dt
        self.y += self.kb_vy * ratio * dt
        self.clamp_to_arena()
        self.kb_time -= dt
        return self.kb_time > 0

    def separate_from(self, other):
        """겹친 만큼의 절반을 밀어낸다. (상대도 같은 처리를 하므로 합쳐서 완전히 분리된다)"""
        dx, dy = self.x - other.x, self.y - other.y
        overlap_x = (self.half + other.half) - abs(dx)
        overlap_y = (self.half + other.half) - abs(dy)
        if overlap_x <= 0 or overlap_y <= 0:
            return
        # AABB이므로 덜 겹친 축으로 밀어내는 것이 가장 짧은 이동이다.
        if overlap_x < overlap_y:
            self.x += (overlap_x / 2) * (1 if dx >= 0 else -1)
        else:
            self.y += (overlap_y / 2) * (1 if dy >= 0 else -1)

    # ------------------------------------------------------------ 피해
    def take_damage(self, amount):
        if self.dead:
            return
        self.hp -= amount
        self.hit_flash = config.HIT_FLASH_TIME
        if self.hp <= 0:
            self.die()

    def die(self):
        self.dead = True
        game_world.remove_object(self)

    def on_enemy_collision(self, other):
        """다른 적과 부딪혔을 때. 면역 중이 아니면 피해를 입고 넉백된다."""
        if self.collision_immune <= 0:
            self.collision_immune = config.ENEMY_COLLISION_IMMUNE
            self.last_hit_chain = None
            self.take_damage(config.ENEMY_COLLISION_DAMAGE)
            if not self.dead:
                self.start_knockback(other.x, other.y)
        self.separate_from(other)

    def is_on_screen(self):
        return 0 <= self.x <= config.SCREEN_W and 0 <= self.y <= config.SCREEN_H

    def body_color(self, color):
        """피격 번쩍임 중이면 흰색, 아니면 원래 색."""
        return (255, 255, 255) if self.hit_flash > 0 else color

    # ------------------------------------------------------------ 게임 루프
    def update(self):
        dt = game_framework.frame_time
        self.collision_immune = max(0.0, self.collision_immune - dt)
        self.hit_flash = max(0.0, self.hit_flash - dt)
        self.state_machine.update()

    def draw(self):
        self.state_machine.draw()
        if game_world.show_bb:
            draw_rectangle(*self.get_bb())

    def get_bb(self):
        return self.x - self.half, self.y - self.half, self.x + self.half, self.y + self.half

    def handle_collision(self, group, other):
        if self.dead:
            return
        if group == 'enemy:enemy':
            self.on_enemy_collision(other)
