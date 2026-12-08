# 아레나 배경 이미지(resource/image/background/arena.png)를 만드는 스크립트.
#
# PixelLab으로 생성한 32px Wang 타일셋(tileset.png + tileset.json)을 이어 붙여 1280x720 한 장으로 만든다.
# 게임에서는 완성된 한 장만 그리면 되므로 매 프레임 타일 수백 개를 그리지 않아도 된다.
#
# Wang 타일: 타일의 네 모서리(꼭짓점)가 각각 lower(금속 바닥)인지 upper(청록 회로 바닥)인지에 따라
# 알맞은 타일을 고른다. 그래서 "꼭짓점 격자"에 무늬를 그리면 경계가 자연스럽게 이어진다.
#
# 실행: python tools/make_background.py   (배치를 바꾸면 다시 실행해서 arena.png를 갱신한다)

import ctypes
import json
import os
import sys

from sdl2 import SDL_Rect, SDL_CreateRGBSurface, SDL_BlitSurface, SDL_FreeSurface
from sdl2.sdlimage import IMG_Load, IMG_SavePNG

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import config  # noqa: E402

BG_DIR = os.path.join(config.IMAGE_DIR, 'background')
TILE = 32
W, H = config.SCREEN_W, config.SCREEN_H
COLS = W // TILE                 # 40칸
ROWS = -(-H // TILE)             # 23칸 (720 / 32 = 22.5 이므로 올림)
OFFSET_Y = (ROWS * TILE - H) // 2  # 남는 16px을 위아래로 반씩 잘라 가운데 맞춘다.


def is_upper(c, r):
    """꼭짓점 (c, r)이 청록 회로 바닥이면 True. (c: 0~COLS, r: 0~ROWS, r=0이 화면 위쪽)"""
    cc, cr = COLS // 2, ROWS // 2   # 가운데 꼭짓점
    dx, dy = abs(c - cc), abs(r - cr)

    # 1) 아레나 테두리: 바깥에서 한 칸 안쪽을 따라 빛나는 선
    if (c in (1, COLS - 1) and 1 <= r <= ROWS - 1) or (r in (1, ROWS - 1) and 1 <= c <= COLS - 1):
        return True
    # 2) 가운데 사각 링
    if max(dx, dy) == 3:
        return True
    # 3) 가운데 점
    if dx == 0 and dy == 0:
        return True
    # 4) 네 귀퉁이 쪽 작은 패드 (적이 몰려드는 바깥 영역의 표시)
    for px, py in ((8, 6), (COLS - 8, 6), (8, ROWS - 6), (COLS - 8, ROWS - 6)):
        if abs(c - px) <= 1 and abs(r - py) <= 1 and (c, r) != (px, py):
            return True
    return False


def load_tiles():
    """(NW, NE, SW, SE) 모서리 조합 -> 시트 안의 타일 영역."""
    with open(os.path.join(BG_DIR, 'tileset.json'), encoding='utf-8') as f:
        meta = json.load(f)
    tiles = {}
    for t in meta['tileset_data']['tiles']:
        k = t['corners']
        key = tuple(k[d] == 'upper' for d in ('NW', 'NE', 'SW', 'SE'))
        b = t['bounding_box']
        tiles[key] = SDL_Rect(b['x'], b['y'], b['width'], b['height'])
    assert len(tiles) == 16, '16가지 모서리 조합이 모두 있어야 한다'
    return tiles


def main():
    tiles = load_tiles()
    sheet = IMG_Load(os.path.join(BG_DIR, 'tileset.png').encode('utf-8'))
    if not sheet:
        raise SystemExit('tileset.png를 불러오지 못했습니다')
    out = SDL_CreateRGBSurface(0, W, H, 32, 0x000000ff, 0x0000ff00, 0x00ff0000, 0xff000000)

    for r in range(ROWS):
        for c in range(COLS):
            key = (is_upper(c, r), is_upper(c + 1, r), is_upper(c, r + 1), is_upper(c + 1, r + 1))
            dst = SDL_Rect(c * TILE, r * TILE - OFFSET_Y, TILE, TILE)
            SDL_BlitSurface(sheet, ctypes.byref(tiles[key]), out, ctypes.byref(dst))

    path = os.path.join(BG_DIR, 'arena.png')
    if IMG_SavePNG(out, path.encode('utf-8')) != 0:
        raise SystemExit('arena.png 저장 실패')
    SDL_FreeSurface(out)
    SDL_FreeSurface(sheet)
    print('saved', path)


if __name__ == '__main__':
    main()
