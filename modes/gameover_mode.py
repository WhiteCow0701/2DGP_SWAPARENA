# 게임오버 화면: 결과 표시와 재시작 안내.
# (최종 점수, 최고 점수, 신기록 여부는 3주차 점수 시스템에서 추가)

from pico2d import *

import config
import game_framework
from systems import resource

survived_time = 0.0


def init():
    global survived_time
    from modes import play_mode
    survived_time = play_mode.elapsed_time


def finish():
    pass


def handle_events():
    from modes import play_mode, title_mode

    for event in get_events():
        if event.type == SDL_QUIT:
            game_framework.quit()
        elif event.type == SDL_KEYDOWN:
            if event.key == SDLK_ESCAPE:
                game_framework.quit()
            elif event.key in (SDLK_RETURN, SDLK_KP_ENTER, SDLK_SPACE):
                game_framework.change_mode(play_mode)
            elif event.key == SDLK_t:
                game_framework.change_mode(title_mode)


def update():
    pass


def draw():
    clear_canvas()
    draw_rectangle(0, 0, config.SCREEN_W, config.SCREEN_H, 34, 16, 20, filled=True)

    cx, cy = config.SCREEN_W // 2, config.SCREEN_H // 2
    resource.draw_text_center(resource.get_font(72), cx, cy + 100, 'GAME OVER', (255, 90, 90), 72)
    resource.draw_text_center(resource.get_font(28), cx, cy + 10,
                              f'생존 시간: {survived_time:.1f}초', (255, 255, 255), 28)
    resource.draw_text_center(resource.get_font(22), cx, cy - 80,
                              'Enter / Space: 재시작    T: 타이틀    ESC: 종료', (200, 200, 210), 22)
    update_canvas()
