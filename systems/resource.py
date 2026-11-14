# 폰트 등 리소스 로딩과 캐싱.

import glob
import os

import pico2d

import config

_font_cache = {}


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


def draw_text_center(font, x, y, text, color=(255, 255, 255), size=20):
    """대략적인 가운데 정렬. (pico2d Font는 왼쪽 기준이므로 글자 수로 폭을 추정한다)"""
    width = sum(size if ord(ch) > 0x7F else size * 0.55 for ch in text)
    font.draw(x - width / 2, y, text, color)
