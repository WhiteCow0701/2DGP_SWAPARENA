# 일시정지 메뉴: 플레이 중 ESC를 누르면 play_mode 위에 올라온다. (game_framework.push_mode)
#
# 멈춘 게임 화면을 어둡게 깔고 메뉴를 그린다. 이 모드가 떠 있는 동안 play_mode는 갱신되지 않는다.
#   방향키 위/아래, W/S : 메뉴 선택
#   Enter / Space       : 선택 실행
#   ESC                 : 바로 계속하기

from pico2d import *

import config
import game_framework
from systems import hud, resource

RESUME, RESTART, TITLE, QUIT = range(4)
MENU = [
    (RESUME, '계속하기'),
    (RESTART, '다시 시작'),
    (TITLE, '타이틀로'),
    (QUIT, '게임 종료'),
]

ITEM_GAP = 58        # 메뉴 줄 간격(px)
COLOR_SELECTED = (255, 220, 90)
COLOR_NORMAL = (170, 170, 190)

selected = RESUME
_blink_time = 0.0


def init():
    global selected, _blink_time
    selected = RESUME
    _blink_time = 0.0


def finish():
    pass


def run_selected():
    from modes import play_mode, title_mode

    if selected == RESUME:
        game_framework.pop_mode()
    elif selected == RESTART:
        game_framework.pop_mode()
        game_framework.change_mode(play_mode)
    elif selected == TITLE:
        game_framework.pop_mode()
        game_framework.change_mode(title_mode)
    elif selected == QUIT:
        game_framework.quit()


def handle_events():
    global selected

    for event in get_events():
        if event.type == SDL_QUIT:
            game_framework.quit()
        elif event.type == SDL_KEYDOWN:
            if event.key == SDLK_ESCAPE:
                game_framework.pop_mode()
                return
            elif event.key in (SDLK_UP, SDLK_w):
                selected = (selected - 1) % len(MENU)
            elif event.key in (SDLK_DOWN, SDLK_s):
                selected = (selected + 1) % len(MENU)
            elif event.key in (SDLK_RETURN, SDLK_KP_ENTER, SDLK_SPACE):
                run_selected()
                return   # 모드가 바뀌었으므로 남은 입력은 버린다.


def update():
    global _blink_time
    _blink_time += game_framework.frame_time


def draw():
    from modes import play_mode

    clear_canvas()
    play_mode.draw_scene()          # 멈춘 게임 화면
    resource.draw_overlay(config.PAUSE_DIM[:3], config.PAUSE_DIM[3])

    cx, cy = config.SCREEN_W // 2, config.SCREEN_H // 2
    resource.draw_text_center(resource.get_font(72), cx, cy + 190, 'PAUSED', (90, 235, 255), 72, shadow=5)

    top = cy + 95
    hud.draw_panel(cx - 190, top - ITEM_GAP * len(MENU) - 10, cx + 190, top + 20)
    for i, (item, label) in enumerate(MENU):
        y = top - 18 - ITEM_GAP * i
        if item == selected:
            # 선택된 줄: 밝은 띠와 깜빡이는 화살표
            draw_rectangle(cx - 170, y - 22, cx + 170, y + 22, 44, 48, 70, filled=True)
            if int(_blink_time * 3) % 2 == 0:
                resource.draw_text_center(resource.get_font(30), cx - 130, y, '>', COLOR_SELECTED, 30)
            resource.draw_text_center(resource.get_font(30), cx, y, label, COLOR_SELECTED, 30)
        else:
            resource.draw_text_center(resource.get_font(30), cx, y, label, COLOR_NORMAL, 30)

    resource.draw_text_center(resource.get_font(20), cx, top - ITEM_GAP * len(MENU) - 50,
                              '위/아래: 선택    Enter / Space: 결정    ESC: 계속하기', (200, 200, 215), 20, shadow=2)
    update_canvas()
