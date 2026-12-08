# 폭발 판정 오브젝트.
# 생성된 프레임에 한 번만 범위(AABB) 안의 적과 플레이어에게 피해를 주고,
# 이후에는 연출만 남았다가 사라진다.
#
# 연쇄 폭발: 범위 안의 폭발형은 피해 대신 점화되어 CHAIN_DELAY 뒤에 다음 폭발을 만든다.
#   chain = 0 은 처음 폭발, 1 이상은 연쇄로 생긴 폭발이다.
#   이미 점화된 폭발형은 다시 점화되지 않으므로 무한 연쇄가 생기지 않는다.

from pico2d import draw_circle, draw_rectangle

import config
import game_framework
import game_world
from objects.effect import Effect, has_effect
from objects.floating_text import FloatingText
from systems import resource
from systems.collision import rect_around


class Explosion:
    def __init__(self, x, y, chain=0):
        self.x, self.y = x, y
        self.chain = chain
        self.half = config.EXPLOSION_RANGE
        self.age = 0.0
        self.updates = 0       # update가 호출된 횟수
        self.active = True     # 피해 판정 중인지 (생성 직후 한 프레임만 True)

    @staticmethod
    def spawn(x, y, chain=0):
        """폭발을 만들어 월드와 충돌 그룹에 등록한다."""
        explosion = Explosion(x, y, chain)
        resource.play_sound('explosion.wav', config.EXPLOSION_SOUND_VOLUME)
        Effect.spawn('explosion', x, y)  # 연출 (판정 오브젝트보다 오래 남는다)
        if chain >= 1:
            FloatingText.spawn(x, y + 40, f'CHAIN x{chain + 1}', (255, 230, 90), config.CHAIN_TEXT_TIME)
        game_world.add_object(explosion, config.LAYER_EFFECT)
        game_world.add_collision_pair('explosion:enemy', explosion, None)
        game_world.add_collision_pair('explosion:player', explosion, None)
        return explosion

    def update(self):
        # 생성된 프레임의 충돌 검사가 끝난 다음 update부터는 판정하지 않는다.
        if self.updates >= 1:
            self.active = False
        self.updates += 1

        self.age += game_framework.frame_time
        if self.age >= config.EXPLOSION_TIME:
            game_world.remove_object(self)

    def draw(self):
        if game_world.show_bb:
            draw_rectangle(*self.get_bb(), 255, 160, 0)
        if has_effect('explosion'):
            return  # 이펙트 이미지가 있으면 그것으로 보여 준다.
        t = min(1.0, self.age / config.EXPLOSION_TIME)
        # 빠르게 커졌다가 어두워지며 사라지는 원
        radius = int(self.half * min(1.0, 0.4 + t * 2))
        fade = 1.0 - t
        # 연쇄 폭발은 붉은 기가 더 강하게 표시
        g = 150 if self.chain == 0 else 90
        draw_circle(self.x, self.y, radius, int(255 * fade), int(g * fade), int(40 * fade), filled=True)
        draw_circle(self.x, self.y, radius, 255, 230, 150)

    def get_bb(self):
        return rect_around(self.x, self.y, self.half)

    def handle_collision(self, group, other):
        if not self.active:
            return
        if group == 'explosion:enemy':
            if hasattr(other, 'ignite'):
                other.ignite(chain=self.chain + 1, delay=config.CHAIN_DELAY)
            else:
                other.last_hit_chain = self.chain  # 연쇄 보너스 점수 계산용 (systems/score.py)
                other.take_damage(config.EXPLOSION_DAMAGE_ENEMY)
        elif group == 'explosion:player':
            other.take_hit(config.EXPLOSION_DAMAGE_PLAYER)
