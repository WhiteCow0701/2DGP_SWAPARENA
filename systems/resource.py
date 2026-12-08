# 폰트, 효과음, 이미지 등 리소스 로딩과 캐싱.

import glob
import math
import os

import pico2d
from sdl2 import (SDL_SetTextureColorMod, SDL_SetTextureBlendMode, SDL_SetRenderDrawBlendMode,
                  SDL_BLENDMODE_ADD, SDL_BLENDMODE_BLEND, SDL_BLENDMODE_NONE)

import config

_font_cache = {}
_sound_cache = {}
_image_cache = {}

# 캐릭터 스프라이트의 8방향 이름. (resource/image/<종류>/<방향>.png)
# 각도 0도(오른쪽)부터 반시계 방향 순서.
DIRECTIONS = ('east', 'north-east', 'north', 'north-west',
              'west', 'south-west', 'south', 'south-east')


def _font_path():
    """resource/font 안의 ttf를 우선 사용하고, 없으면 pico2d에 포함된 한글 폰트를 사용한다."""
    candidates = sorted(glob.glob(os.path.join(config.FONT_DIR, '*.ttf')))
    if candidates:
        return candidates[0]
    return os.path.join(os.path.dirname(pico2d.__file__), 'data', 'ConsolaMalgun.ttf')


def get_font(size=20):
    if size not in _font_cache:
        _font_cache[size] = pico2d.load_font(_font_path(), size)
    return _font_cache[size]


def draw_text_center(font, x, y, text, color=(255, 255, 255), size=20, shadow=0):
    """대략적인 가운데 정렬. (pico2d Font는 왼쪽 기준이므로 글자 수로 폭을 추정한다)

    shadow가 0보다 크면 그만큼 오른쪽 아래에 검은 그림자를 먼저 그려 이미지 위에서도 잘 읽히게 한다.
    """
    width = sum(size if ord(ch) > 0x7F else size * 0.55 for ch in text)
    if shadow > 0:
        font.draw(x - width / 2 + shadow, y - shadow, text, (8, 10, 16))
    font.draw(x - width / 2, y, text, color)


def draw_overlay(color, alpha):
    """화면 전체에 반투명 색을 덮는다. (일시정지 화면에서 게임 화면을 어둡게 할 때)"""
    renderer = pico2d.pico2d.renderer
    SDL_SetRenderDrawBlendMode(renderer, SDL_BLENDMODE_BLEND)
    pico2d.draw_rectangle(0, 0, config.SCREEN_W, config.SCREEN_H, *color, alpha, filled=True)
    SDL_SetRenderDrawBlendMode(renderer, SDL_BLENDMODE_NONE)


def load_image_or_none(*path_parts, tint=None):
    """resource/image 아래의 이미지를 불러온다. 실패하면 경고만 출력하고 None. tint는 곱할 색."""
    path = os.path.join(config.IMAGE_DIR, *path_parts)
    try:
        image = pico2d.load_image(path)
    except Exception as e:
        print(f'[image] 이미지를 불러오지 못했습니다: {path} ({e!r})')
        return None
    if tint is not None:
        SDL_SetTextureColorMod(image.texture, *tint)
    return image


def play_sound(name, volume=64):
    """resource/sound/<name> 효과음을 재생한다. 오디오 장치가 없거나 파일이 없으면 경고만 출력하고 넘어간다."""
    if name not in _sound_cache:
        path = os.path.join(config.SOUND_DIR, name)
        try:
            wav = pico2d.load_wav(path)
            wav.set_volume(volume)
        except Exception as e:
            print(f'[sound] 효과음을 불러오지 못했습니다: {path} ({e!r})')
            wav = None
        _sound_cache[name] = wav
    if _sound_cache[name] is not None:
        _sound_cache[name].play()


# ---------------------------------------------------------------- 캐릭터 스프라이트
def facing_from(dx, dy, default='south'):
    """이동 벡터 (dx, dy)를 8방향 이름으로 바꾼다. 움직이지 않았으면 default를 그대로 쓴다."""
    if abs(dx) < 1e-6 and abs(dy) < 1e-6:
        return default
    index = round(math.atan2(dy, dx) / (math.pi / 4)) % 8
    return DIRECTIONS[index]


def get_sprite(kind, direction):
    """resource/image/<kind>/<direction>.png 이미지. 파일이 없으면 경고만 출력하고 None."""
    key = (kind, direction)
    if key not in _image_cache:
        path = os.path.join(config.IMAGE_DIR, kind, direction + '.png')
        try:
            _image_cache[key] = pico2d.load_image(path)
        except Exception as e:
            print(f'[image] 이미지를 불러오지 못했습니다: {path} ({e!r})')
            _image_cache[key] = None
    return _image_cache[key]


def draw_sprite(kind, direction, x, y, size, tint=None, flash=False):
    """(x, y)를 중심으로 size x size 크기로 스프라이트를 그린다.

    tint  : (r, g, b) 곱하기 색. 어둡게 하거나 붉게 물들일 때 사용한다.
    flash : True면 같은 그림을 두 번 더 더해(가산 혼합) 하얗게 번쩍이게 한다.
    이미지가 없으면 아무것도 그리지 않고 False를 돌려준다. (호출한 쪽에서 임시 도형으로 대신 그린다)
    """
    image = get_sprite(kind, direction)
    if image is None:
        return False
    if tint is not None:
        SDL_SetTextureColorMod(image.texture, *tint)
    image.draw(x, y, size, size)
    if tint is not None:
        SDL_SetTextureColorMod(image.texture, 255, 255, 255)
    if flash:
        SDL_SetTextureBlendMode(image.texture, SDL_BLENDMODE_ADD)
        image.draw(x, y, size, size)
        image.draw(x, y, size, size)
        SDL_SetTextureBlendMode(image.texture, SDL_BLENDMODE_BLEND)
    return True
