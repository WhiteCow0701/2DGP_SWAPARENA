# 타이틀 화면: 키 아트 위에 게임 제목, 최고 점수, 시작 안내 표시.
#
# 키 아트(resource/image/title/key_art.png)는 PixelLab으로 만든 320x180 픽셀아트로,
# 정확히 4배(1280x720)로 그려 픽셀이 고르게 보이게 한다. 이미지가 없으면 단색 배경을 쓴다.

from pico2d import *

import config
import game_framework
from systems import resource, score

_blink_time = 0.0
high_score = 0
key_art = None


def init():
    global _blink_time, high_score, key_art
    _blink_time = 0.0
    high_score = score.load_high_score()
    if key_art is None:
        # 글자가 잘 읽히도록 살짝 어둡게 그린다.
        key_art = resource.load_image_or_none('title', 'key_art.png', tint=config.TITLE_ART_TINT)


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
    cx = config.SCREEN_W // 2
    if key_art is not None:
        key_art.draw(cx, config.SCREEN_H // 2, config.SCREEN_W, config.SCREEN_H)
    else:
        draw_rectangle(0, 0, config.SCREEN_W, config.SCREEN_H, 20, 22, 34, filled=True)

    # 제목: SWAP은 스왑 이펙트와 같은 청록색, ARENA는 노란색
    big = resource.get_font(88)
    resource.draw_text_center(big, cx - 150, 640, 'SWAP', (90, 235, 255), 88, shadow=6)
    resource.draw_text_center(big, cx + 120, 640, 'ARENA', (255, 220, 90), 88, shadow=6)
    resource.draw_text_center(resource.get_font(24), cx, 575,
                              '공격 버튼은 없다. 적과 자리를 바꿔라.', (235, 235, 245), 24, shadow=3)

    # 최고 점수 (오른쪽 위)
    resource.draw_text_center(resource.get_font(26), config.SCREEN_W - 130, config.SCREEN_H - 30,
                              f'BEST  {high_score}', (255, 220, 90), 26, shadow=3)

    if int(_blink_time * 2) % 2 == 0:
        resource.draw_text_center(resource.get_font(30), cx, 95,
                                  'Enter / Space 를 눌러 시작', (255, 255, 255), 30, shadow=4)

    resource.draw_text_center(resource.get_font(18), cx, 40,
                              '이동: 방향키 / WASD    스왑: Space    종료: ESC', (200, 205, 220), 18, shadow=2)
    update_canvas()
