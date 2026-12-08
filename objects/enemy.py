# 모든 적의 기본 클래스.
# 위치, 체력, 속도, 충돌 피해 면역 타이머, 넉백, 스왑 돌격, 바운딩 박스, 피해 처리를 공통으로 담당한다.

import math
import random

from pico2d import draw_rectangle, draw_line, clamp

import config
import game_framework
import game_world
from objects.effect import Effect
from systems import resource, score


def launch_event(e):
    return e[0] == 'LAUNCH'


class Launched:
    """스왑된 직후, 가장 큰 적 무리 쪽으로 빠르게 직선 돌격하는 상태. (모든 적 공용)"""

    def __init__(self, enemy):
        self.enemy = enemy

    def enter(self, e):
        pass

    def exit(self, e):
        pass

    def do(self):
        en = self.enemy
        if not en.apply_launch():
            en.on_launch_end()

    def draw(self):
        en = self.enemy
        # 진행 반대 방향으로 잔상 선
        tail = en.half + 24
        draw_line(en.x - en.launch_dx * tail, en.y - en.launch_dy * tail, en.x, en.y, 255, 230, 120)
        en.draw_body()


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
        self.launch_dx = self.launch_dy = 0.0  # 돌격 방향 (단위 벡터)
        self.launch_left = 0.0                 # 남은 돌격 거리(px)
        self.facing = 'south'                  # 스프라이트 방향 (이동 방향)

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
        # 세로는 그림 높이 기준으로 막아 머리나 발이 화면 밖으로 잘리지 않게 한다.
        half_h = max(self.half, config.SPRITE_HALF_H)
        self.y = clamp(half_h, self.y, config.SCREEN_H - half_h)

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

    # ------------------------------------------------------------ 스왑 돌격
    def find_crowd_center(self):
        """근처 적들 중 가장 많은 적이 모여 있는 무리의 중심을 찾는다. 없으면 None.

        각 적을 기준으로 CROWD_RADIUS 안의 적 수를 세어 가장 많은 무리를 고르고,
        수가 같으면 가까운 무리를 고른다. 무리 구성원들의 평균 위치를 돌려준다.
        """
        r2 = config.LAUNCH_SEARCH_RADIUS ** 2
        others = [e for e in game_world.objects_at(config.LAYER_ENEMY)
                  if e is not self and not e.dead and e.is_on_screen()
                  and (e.x - self.x) ** 2 + (e.y - self.y) ** 2 <= r2]
        if not others:
            return None

        crowd_r2 = config.CROWD_RADIUS ** 2
        best_key, best_members = None, None
        for c in others:
            members = [e for e in others if (e.x - c.x) ** 2 + (e.y - c.y) ** 2 <= crowd_r2]
            key = (len(members), -((c.x - self.x) ** 2 + (c.y - self.y) ** 2))
            if best_key is None or key > best_key:
                best_key, best_members = key, members

        n = len(best_members)
        return sum(e.x for e in best_members) / n, sum(e.y for e in best_members) / n

    def launch_to_crowd(self):
        """가장 큰 무리 쪽으로 돌격을 시작한다. 근처에 다른 적이 없으면 False."""
        center = self.find_crowd_center()
        if center is None:
            return False
        tx, ty = center
        dx, dy = tx - self.x, ty - self.y
        dist = math.hypot(dx, dy)
        if dist < 1:
            return False
        self.launch_dx, self.launch_dy = dx / dist, dy / dist
        self.launch_left = dist
        self.collision_immune = 0.0   # 도착한 무리와 확실히 충돌 피해가 나도록 면역 해제
        self.kb_time = 0.0
        self.state_machine.handle_state_event(('LAUNCH', None))
        return True

    def apply_launch(self):
        """돌격 방향으로 이동한다. 목표 지점에 도착하면 False."""
        step = min(config.LAUNCH_SPEED * game_framework.frame_time, self.launch_left)
        self.x += self.launch_dx * step
        self.y += self.launch_dy * step
        self.launch_left -= step
        self.clamp_to_arena()
        return self.launch_left > 0

    def on_launch_end(self):
        """무리에 도착했을 때. 기본은 다시 추격 상태로 돌아간다."""
        self.state_machine.handle_state_event(('TIME_OUT', None))

    def draw_body(self):
        """기본 모습. 하위 클래스에서 구현한다."""
        pass

    def draw_sprite(self, kind, tint=None, scale=1.0, flash=None):
        """resource/image/<kind>/ 의 이미지를 바라보는 방향에 맞춰 그린다. 이미지가 없으면 False.

        flash를 주지 않으면 피격 번쩍임 중일 때 하얗게 번쩍인다.
        """
        if flash is None:
            flash = self.hit_flash > 0
        size = config.ENEMY_DRAW_SIZE * scale
        return resource.draw_sprite(kind, self.facing, self.x, self.y, size, tint, flash)

    def update_facing(self, old_x, old_y):
        """이번 프레임에 움직인 방향을 바라본다. 넉백으로 밀려날 때는 방향을 유지한다."""
        if self.kb_time > 0:
            return
        self.facing = resource.facing_from(self.x - old_x, self.y - old_y, self.facing)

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
        self.on_killed()

    def on_killed(self):
        """처치되었을 때 점수를 더한다. (폭발형은 폭발할 때 호출)"""
        score.on_enemy_killed(self)

    def collision_damage(self):
        """이 적과 부딪힌 상대가 입는 피해량. (돌진형은 돌진 중에 더 크다)"""
        return config.ENEMY_COLLISION_DAMAGE

    def on_enemy_collision(self, other):
        """다른 적과 부딪혔을 때. 면역 중이 아니면 피해를 입고 넉백된다."""
        if self.collision_immune <= 0:
            self.collision_immune = config.ENEMY_COLLISION_IMMUNE
            self.last_hit_chain = None
            # 한 번의 충돌을 두 적이 각각 처리하므로, 상대가 방금(이번 충돌에서) 이펙트를 만들었으면 생략한다.
            if other.collision_immune != config.ENEMY_COLLISION_IMMUNE:
                Effect.spawn('hit', (self.x + other.x) / 2, (self.y + other.y) / 2)
            self.take_damage(other.collision_damage())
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
        old_x, old_y = self.x, self.y
        self.state_machine.update()
        self.update_facing(old_x, old_y)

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
