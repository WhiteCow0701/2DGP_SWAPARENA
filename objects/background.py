# 아레나 배경.
#
# resource/image/background/arena.png (tools/make_background.py로 PixelLab 타일셋을 이어 붙여 만든 1280x720 이미지)를
# 화면 가운데에 그린다. 캐릭터가 잘 보이도록 BACKGROUND_TINT로 살짝 어둡게 그린다.
# 이미지가 없으면 기존 임시 도형(격자)으로 그린다.

import os

from pico2d import draw_rectangle, draw_line, load_image
from sdl2 import SDL_SetTextureColorMod

import config

GRID = 64


class Background:
    def __init__(self):
        path = os.path.join(config.IMAGE_DIR, 'background', 'arena.png')
        try:
            self.image = load_image(path)
            SDL_SetTextureColorMod(self.image.texture, *config.BACKGROUND_TINT)
        except Exception as e:
            print(f'[image] 배경 이미지를 불러오지 못했습니다: {path} ({e!r})')
            self.image = None

    def update(self):
        pass

    def draw(self):
        if self.image is not None:
            self.image.draw(config.SCREEN_W / 2, config.SCREEN_H / 2)
            return
        draw_rectangle(0, 0, config.SCREEN_W, config.SCREEN_H, 28, 30, 40, filled=True)
        for x in range(0, config.SCREEN_W, GRID):
            draw_line(x, 0, x, config.SCREEN_H, 40, 43, 56)
        for y in range(0, config.SCREEN_H, GRID):
            draw_line(0, y, config.SCREEN_W, y, 40, 43, 56)
        draw_rectangle(1, 1, config.SCREEN_W - 2, config.SCREEN_H - 2, 90, 95, 120)
