# 스프라이트 시트 이펙트 (폭발, 스왑, 피격).
#
# resource/image/effect/<name>.png + <name>.json (PixelLab VFX Creator에서 내보낸 Aseprite 형식)을
# 한 번 재생하고 스스로 사라진다. 게임 판정과는 관계없는 연출 전용 오브젝트다.
#
# JSON의 meta.anchor는 이펙트의 기준점(프레임 왼쪽 위 기준 픽셀 좌표)이다.
# spawn(x, y)의 (x, y)가 이 기준점에 오도록 그린다. (폭발/피격은 중심, 스왑은 발밑)

import json
import os

from pico2d import load_image

import config
import game_framework
import game_world

# 끝부분이 비어 있는 프레임은 재생하지 않는다. (이펙트 이름 -> 재생할 프레임 수)
PLAY_FRAMES = {'hit': 5}

_sheets = {}  # name -> _Sheet 또는 None(불러오기 실패)


class _Sheet:
    def __init__(self, name):
        base = os.path.join(config.IMAGE_DIR, 'effect', name)
        with open(base + '.json', encoding='utf-8') as f:
            meta = json.load(f)
        self.image = load_image(base + '.png')
        sheet_h = meta['meta']['size']['h']
        anchor = meta['meta']['anchor']

        frames = meta['frames'][:PLAY_FRAMES.get(name)]
        # pico2d의 clip_draw는 왼쪽 아래가 원점이므로 y를 뒤집어 둔다.
        self.rects = [(f['frame']['x'], sheet_h - f['frame']['y'] - f['frame']['h'],
                       f['frame']['w'], f['frame']['h']) for f in frames]
        self.durations = [f['duration'] / 1000 for f in frames]
        self.total = sum(self.durations)
        w, h = frames[0]['frame']['w'], frames[0]['frame']['h']
        # 기준점에서 프레임 중심까지의 거리 (화면 좌표, y 위쪽이 +)
        self.offset_x = w / 2 - anchor['x']
        self.offset_y = anchor['y'] - h / 2


def _get_sheet(name):
    if name not in _sheets:
        try:
            _sheets[name] = _Sheet(name)
        except Exception as e:
            print(f'[image] 이펙트를 불러오지 못했습니다: {name} ({e!r})')
            _sheets[name] = None
    return _sheets[name]


def has_effect(name):
    return _get_sheet(name) is not None


class Effect:
    def __init__(self, sheet, x, y):
        self.sheet = sheet
        self.x, self.y = x, y
        self.age = 0.0

    @staticmethod
    def spawn(name, x, y):
        """이펙트를 만들어 월드에 추가한다. 이미지가 없으면 아무것도 하지 않고 None."""
        sheet = _get_sheet(name)
        if sheet is None:
            return None
        effect = Effect(sheet, x, y)
        game_world.add_object(effect, config.LAYER_EFFECT)
        return effect

    def update(self):
        self.age += game_framework.frame_time
        if self.age >= self.sheet.total:
            game_world.remove_object(self)

    def frame_index(self):
        t = self.age
        for i, d in enumerate(self.sheet.durations):
            if t < d:
                return i
            t -= d
        return len(self.sheet.durations) - 1

    def draw(self):
        left, bottom, w, h = self.sheet.rects[self.frame_index()]
        self.sheet.image.clip_draw(left, bottom, w, h,
                                   self.x + self.sheet.offset_x, self.y + self.sheet.offset_y)
