# 아레나 배경. 4주차에 이미지로 교체하기 전까지 임시 도형(격자)으로 그린다.

from pico2d import draw_rectangle, draw_line

import config

GRID = 64


class Background:
    def update(self):
        pass

    def draw(self):
        draw_rectangle(0, 0, config.SCREEN_W, config.SCREEN_H, 28, 30, 40, filled=True)
        for x in range(0, config.SCREEN_W, GRID):
            draw_line(x, 0, x, config.SCREEN_H, 40, 43, 56)
        for y in range(0, config.SCREEN_H, GRID):
            draw_line(0, y, config.SCREEN_W, y, 40, 43, 56)
        draw_rectangle(1, 1, config.SCREEN_W - 2, config.SCREEN_H - 2, 90, 95, 120)
