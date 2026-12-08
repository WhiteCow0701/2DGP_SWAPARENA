# 폭발형 (Bomber): 추격형보다 느리게 플레이어를 쫓다가, 조건을 만족하면 점화 후 폭발한다.
#
# 폭발 조건: 플레이어와 접촉 / 다른 적과 충돌해 체력 0 / 다른 폭발에 휘말림
# 상태: Chase -> Fuse -> (Explode: Explosion 생성 후 자신 제거)
#       Chase -> Launched(스왑 후 무리로 돌격) -> 부딪히거나 도착하면 Fuse

from pico2d import draw_circle

import config
import game_framework
import game_world
from objects.enemy import Enemy, Launched, launch_event
from objects.explosion import Explosion
from state_machine import StateMachine, time_out


def ignite_event(e):
    return e[0] == 'IGNITE'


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
        self.enemy.draw_body()


class Fuse:
    """이동 정지, 점멸 표시. 점화 시간이 지나면 폭발한다."""

    def __init__(self, enemy):
        self.enemy = enemy
        self.timer = 0.0

    def enter(self, e):
        # 이벤트 값으로 지연 시간이 오면(연쇄 폭발) 그 값을, 아니면 기본 점화 시간을 쓴다.
        delay = e[1] if e[0] == 'IGNITE' and e[1] is not None else config.BOMBER_FUSE_TIME
        self.timer = delay

    def exit(self, e):
        pass

    def do(self):
        self.timer -= game_framework.frame_time
        if self.timer <= 0:
            self.enemy.explode()

    def draw(self):
        en = self.enemy
        blink = int(self.timer * 60) % 2 == 0
        color = (255, 255, 255) if blink else (255, 80, 40)
        # 점화 중: 살짝 커진 채로 하얗게 / 붉게 번갈아 깜빡인다.
        if en.draw_sprite('bomber', None if blink else (255, 150, 120), scale=1.15, flash=blink):
            return
        draw_circle(en.x, en.y, int(en.half * 1.15), *color, filled=True)


class Bomber(Enemy):
    def __init__(self, x, y, target):
        super().__init__(x, y, target, config.BOMBER_HP, config.BOMBER_SPEED, config.BOMBER_SIZE)
        self.ignited = False   # 이미 점화되었는지 (중복 점화/중복 폭발 방지)
        self.chain = 0         # 이 폭발형이 만들 폭발의 연쇄 단계

        self.CHASE = Chase(self)
        self.FUSE = Fuse(self)
        self.LAUNCHED = Launched(self)
        self.state_machine = StateMachine(self.CHASE, {
            self.CHASE: {ignite_event: self.FUSE, launch_event: self.LAUNCHED},
            self.LAUNCHED: {ignite_event: self.FUSE, time_out: self.CHASE},
            self.FUSE: {},
        })

    def draw_body(self):
        if self.draw_sprite('bomber'):
            return
        draw_circle(self.x, self.y, int(self.half), *self.body_color((240, 150, 40)), filled=True)
        draw_circle(self.x, self.y, int(self.half * 0.45), 60, 30, 10, filled=True)
        draw_circle(self.x, self.y, int(self.half), 255, 220, 150)

    def on_launch_end(self):
        # 무리 한가운데에 도착하면 부딪히지 않았더라도 점화해 폭발이 잘 일어나게 한다.
        if config.LAUNCHED_BOMBER_IGNITE:
            self.ignite()
        else:
            super().on_launch_end()

    def ignite(self, chain=0, delay=None):
        """점화한다. 폭발에 휘말린 경우 chain(연쇄 단계)과 delay(연쇄 지연)가 주어진다."""
        if self.ignited or self.dead:
            return
        self.ignited = True
        self.chain = chain
        self.last_hit_chain = chain - 1 if chain >= 1 else None
        self.state_machine.handle_state_event(('IGNITE', delay))

    def die(self):
        # 폭발형은 체력이 0이 되면 바로 사라지지 않고 점화된다.
        self.ignite()

    def explode(self):
        if self.dead:
            return
        Explosion.spawn(self.x, self.y, self.chain)
        self.dead = True
        game_world.remove_object(self)
        self.on_killed()

    def handle_collision(self, group, other):
        if self.dead:
            return
        if group == 'player:enemy':
            self.ignite()
        else:
            super().handle_collision(group, other)
