# 플레이 화면 UI: 체력, 점수, 스왑 쿨타임, 경과 시간.
#
#   왼쪽 위   : 체력 칸, 스왑 쿨타임 게이지
#   가운데 위 : 현재 점수, 최고 점수
#   오른쪽 위 : 경과 시간

from pico2d import draw_rectangle

import config
from systems import resource

MARGIN = 20
HP_BOX = 22         # 체력 한 칸 크기(px)
HP_GAP = 6
SWAP_BAR_W = 160
SWAP_BAR_H = 12

COLOR_TEXT = (230, 230, 240)
COLOR_DIM = (150, 150, 170)
COLOR_HP = (255, 90, 90)
COLOR_READY = (255, 220, 90)
COLOR_COOL = (120, 160, 220)


def draw_panel(left, bottom, right, top):
    """글자가 배경 격자와 섞이지 않도록 어두운 판을 깐다."""
    draw_rectangle(left, bottom, right, top, 16, 17, 24, filled=True)
    draw_rectangle(left, bottom, right, top, 70, 74, 96)


def draw_hp(player, left, top):
    font = resource.get_font(18)
    font.draw(left, top - HP_BOX / 2, 'HP', COLOR_DIM)
    x = left + 36
    # 무적 중(피격 직후)에는 남은 칸이 깜빡인다.
    blink = player.invincible > 0 and int(player.invincible * 10) % 2 == 0
    for i in range(config.PLAYER_HP):
        l, b, r, t = x, top - HP_BOX, x + HP_BOX, top
        if i < player.hp:
            color = (255, 200, 200) if blink else COLOR_HP
            draw_rectangle(l, b, r, t, *color, filled=True)
        draw_rectangle(l, b, r, t, 255, 170, 170)
        x += HP_BOX + HP_GAP


def draw_swap(player, left, top):
    font = resource.get_font(18)
    font.draw(left, top - SWAP_BAR_H / 2, 'SWAP', COLOR_DIM)
    x = left + 56
    ratio = 1.0 - player.swap_cooldown / config.SWAP_COOLDOWN
    ready = player.can_swap()
    draw_rectangle(x, top - SWAP_BAR_H, x + SWAP_BAR_W, top, 50, 50, 64, filled=True)
    if ratio > 0:
        color = COLOR_READY if ready else COLOR_COOL
        draw_rectangle(x, top - SWAP_BAR_H, x + SWAP_BAR_W * ratio, top, *color, filled=True)
    draw_rectangle(x, top - SWAP_BAR_H, x + SWAP_BAR_W, top, 160, 160, 190)
    label = 'READY' if ready else f'{player.swap_cooldown:.1f}s'
    font.draw(x + SWAP_BAR_W + 10, top - SWAP_BAR_H / 2, label, COLOR_READY if ready else COLOR_COOL)


def draw_score(score_board, high_score):
    cx, top = config.SCREEN_W / 2, config.SCREEN_H - MARGIN
    draw_panel(cx - 130, top - 66, cx + 130, top + 6)
    resource.draw_text_center(resource.get_font(32), cx, top - 18, f'{score_board.total}', COLOR_TEXT, 32)
    best = max(high_score, score_board.total)
    color = COLOR_READY if score_board.total > high_score > 0 else COLOR_DIM
    resource.draw_text_center(resource.get_font(16), cx, top - 50, f'BEST {best}', color, 16)


def draw_time(elapsed):
    minutes, seconds = divmod(int(elapsed), 60)
    font = resource.get_font(22)
    right, top = config.SCREEN_W - MARGIN, config.SCREEN_H - MARGIN
    draw_panel(right - 96, top - 34, right + 6, top + 6)
    font.draw(right - 84, top - 14, f'{minutes:02d}:{seconds:02d}', COLOR_TEXT)


def draw(player, score_board, high_score, elapsed):
    left, top = MARGIN, config.SCREEN_H - MARGIN
    draw_panel(left - 6, top - 66, left + 290, top + 6)
    draw_hp(player, left, top - 4)
    draw_swap(player, left, top - 44)
    draw_score(score_board, high_score)
    draw_time(elapsed)
