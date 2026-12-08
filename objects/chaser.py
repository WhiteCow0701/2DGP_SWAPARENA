# 추격형 (Chaser): 항상 플레이어를 향해 일정 속도로 직선 이동한다.
# 다른 적과 부딪히면 피해를 입고 잠시 넉백된다.

from pico2d import draw_circle

import config
from objects.enemy import Enemy, Launched, launch_event
from state_machine import StateMachine, time_out


def knockback_event(e):
    return e[0] == 'KNOCKBACK'


def draw_chaser(en, color, tint=None):
    if en.draw_sprite('chaser', tint):
        return
    draw_circle(en.x, en.y, int(en.half), *en.body_color(color), filled=True)
    draw_circle(en.x, en.y, int(en.half), 255, 170, 170)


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
        draw_chaser(self.enemy, (170, 50, 50), tint=(180, 140, 140))


class Chaser(Enemy):
    def __init__(self, x, y, target):
        super().__init__(x, y, target, config.CHASER_HP, config.CHASER_SPEED, config.CHASER_SIZE)
        self.CHASE = Chase(self)
        self.KNOCKBACK = Knockback(self)
        self.LAUNCHED = Launched(self)
        self.state_machine = StateMachine(self.CHASE, {
            self.CHASE: {knockback_event: self.KNOCKBACK, launch_event: self.LAUNCHED},
            self.KNOCKBACK: {time_out: self.CHASE, knockback_event: self.KNOCKBACK,
                             launch_event: self.LAUNCHED},
            # 돌격 중 다른 적과 부딪히면 피해를 입고 넉백된다.
            self.LAUNCHED: {time_out: self.CHASE, knockback_event: self.KNOCKBACK},
        })

    def draw_body(self):
        draw_chaser(self, (230, 70, 70))
