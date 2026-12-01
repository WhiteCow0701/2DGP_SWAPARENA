# 타이틀 화면: 게임 제목, 최고 점수, 시작 안내 표시.

from pico2d import *

import config
import game_framework
from systems import resource, score

_blink_time = 0.0
high_score = 0


def init():
    global _blink_time, high_score
    _blink_time = 0.0
    high_score = score.load_high_score()


def finish():
    pass


def handle_events():
    from modes import play_mode

    for event in get_events():
        if event.type == SDL_QUIT:
            game_framework.quit()
        elif event.type == SDL_KEYDOWN:
            if event.key == SDLK_ESCAPE:
                game_framework.quit()
            elif event.key in (SDLK_RETURN, SDLK_KP_ENTER, SDLK_SPACE):
                game_framework.change_mode(play_mode)


def update():
    global _blink_time
    _blink_time += game_framework.frame_time


def draw():
    clear_canvas()
    draw_rectangle(0, 0, config.SCREEN_W, config.SCREEN_H, 20, 22, 34, filled=True)

    cx, cy = config.SCREEN_W // 2, config.SCREEN_H // 2
    resource.draw_text_center(resource.get_font(72), cx, cy + 100, 'SWAP ARENA', (255, 220, 90), 72)
    resource.draw_text_center(resource.get_font(22), cx, cy + 30,
                              '공격 버튼은 없다. 적과 자리를 바꿔라.', (200, 200, 210), 22)
    resource.draw_text_center(resource.get_font(26), cx, cy - 20, f'BEST  {high_score}', (255, 220, 90), 26)

    if int(_blink_time * 2) % 2 == 0:
        resource.draw_text_center(resource.get_font(26), cx, cy - 80,
                                  'Enter / Space 를 눌러 시작', (255, 255, 255), 26)

    resource.draw_text_center(resource.get_font(18), cx, 60,
                              '이동: 방향키 / WASD    스왑: Space    종료: ESC', (150, 150, 170), 18)
    update_canvas()
