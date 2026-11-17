# 잠시 위로 떠오르다 사라지는 글자 (연쇄 표시 등)

import config
import game_framework
import game_world
from systems import resource


class FloatingText:
    RISE_SPEED = 40  # px/s

    def __init__(self, x, y, text, color, duration, size=22):
        self.x, self.y = x, y
        self.text = text
        self.color = color
        self.duration = duration
        self.size = size
        self.age = 0.0

    @staticmethod
    def spawn(x, y, text, color=(255, 255, 255), duration=0.8, size=22):
        ft = FloatingText(x, y, text, color, duration, size)
        game_world.add_object(ft, config.LAYER_EFFECT)
        return ft

    def update(self):
        dt = game_framework.frame_time
        self.age += dt
        self.y += self.RISE_SPEED * dt
        if self.age >= self.duration:
            game_world.remove_object(self)

    def draw(self):
        resource.draw_text_center(resource.get_font(self.size), self.x, self.y, self.text, self.color, self.size)
