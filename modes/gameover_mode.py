# 게임오버 화면: 최종 점수, 최고 점수, 신기록 여부 표시와 재시작 안내.
#
# 아레나 배경 이미지를 붉고 어둡게 깔고, 쓰러진 플레이어와 결과 패널을 그린다.
# 이미지가 없으면 단색 배경을 쓴다.

from pico2d import *

import config
import game_framework
from systems import hud, resource, score

final_score = 0
kills = 0
chain_kills = 0
survived_time = 0.0
high_score = 0
new_record = False
_blink_time = 0.0
background = None


def init():
    global final_score, kills, chain_kills, survived_time, high_score, new_record, _blink_time, background
    from modes import play_mode
    board = play_mode.score_board
    final_score, kills, chain_kills = board.total, board.kills, board.chain_kills
    survived_time = board.survive_time
    high_score, new_record = score.submit(final_score)
    _blink_time = 0.0
    if background is None:
        background = resource.load_image_or_none('background', 'arena.png', tint=config.GAMEOVER_BG_TINT)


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
    global _blink_time
    _blink_time += game_framework.frame_time


def draw():
    clear_canvas()
    cx, cy = config.SCREEN_W // 2, config.SCREEN_H // 2
    if background is not None:
        background.draw(cx, cy)
    else:
        draw_rectangle(0, 0, config.SCREEN_W, config.SCREEN_H, 34, 16, 20, filled=True)

    resource.draw_text_center(resource.get_font(80), cx, cy + 245, 'GAME OVER', (255, 90, 90), 80, shadow=5)
    # 쓰러진 플레이어 (어둡게)
    resource.draw_sprite('player', 'south', cx, cy + 140, config.PLAYER_DRAW_SIZE * 2, tint=(120, 110, 130))

    # 결과 패널
    hud.draw_panel(cx - 300, cy - 110, cx + 300, cy + 95)
    resource.draw_text_center(resource.get_font(40), cx, cy + 55, f'SCORE  {final_score}', (255, 255, 255), 40)
    if new_record:
        if int(_blink_time * 3) % 2 == 0:
            resource.draw_text_center(resource.get_font(28), cx, cy + 5, 'NEW RECORD!', (255, 220, 90), 28)
    else:
        resource.draw_text_center(resource.get_font(26), cx, cy + 5, f'BEST  {high_score}', (255, 220, 90), 26)

    detail = f'생존 {survived_time:.1f}초    처치 {kills}    연쇄 처치 {chain_kills}'
    resource.draw_text_center(resource.get_font(22), cx, cy - 60, detail, (200, 200, 210), 22)

    resource.draw_text_center(resource.get_font(22), cx, cy - 190,
                              'Enter / Space: 재시작    T: 타이틀    ESC: 종료', (220, 220, 230), 22, shadow=3)
    update_canvas()
