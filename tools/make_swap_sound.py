# 스왑 효과음(resource/sound/swap.wav)을 합성하는 스크립트. 외부 라이브러리 없이 표준 라이브러리만 쓴다.
#
# 짧고 가볍게 "휙" 하고 위로 빨려 올라가는 순간이동 느낌의 소리를 세 겹으로 만든다.
#   1) 바람 소리 : 노이즈를 대역 통과 필터에 통과시키며 중심 주파수를 낮은 쪽에서 높은 쪽으로 빠르게 올린다.
#   2) 상승음   : 짧게 위로 올라가는 사인파 톤
#   3) 반짝임   : 높은 종소리 네 개(C7, E7, G7, C8)가 차례로 울리는 아르페지오
#
# 실행: python tools/make_swap_sound.py   (아래 수치를 바꾸고 다시 실행하면 소리가 바뀐다)

import math
import os
import random
import struct
import sys
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import config  # noqa: E402

RATE = 44100
LENGTH = 0.5          # 전체 길이(초)
PEAK = 0.8            # 정규화 후 최대 진폭 (0 ~ 1)

# 1) 바람 소리
WHOOSH_FROM, WHOOSH_TO = 400.0, 5000.0   # 중심 주파수 변화(Hz)
WHOOSH_SWEEP = 0.16                      # 주파수를 올리는 시간(초)
WHOOSH_Q = 4.0                           # 클수록 바람 소리가 음정처럼 또렷해진다
WHOOSH_GAIN = 1.4

# 2) 상승음
CHIRP_FROM, CHIRP_TO = 520.0, 1560.0
CHIRP_TIME = 0.12
CHIRP_GAIN = 0.35

# 3) 반짝임 (주파수 Hz, 시작 시간 초)
SPARKLES = [(2093.0, 0.05), (2637.0, 0.09), (3136.0, 0.13), (4186.0, 0.17)]
SPARKLE_DECAY = 0.09     # 종소리가 1/e로 줄어드는 시간(초)
SPARKLE_GAIN = 0.16


def envelope(t, attack, decay):
    """attack 동안 올라가고 이후 지수적으로 줄어드는 포락선."""
    if t < attack:
        return t / attack
    return math.exp(-(t - attack) / decay)


def whoosh(n):
    """중심 주파수가 올라가는 상태 변수 필터(SVF)로 걸러 낸 노이즈."""
    rng = random.Random(7)   # 매번 같은 소리가 나도록 고정
    low = band = 0.0
    out = []
    for i in range(n):
        t = i / RATE
        k = min(1.0, t / WHOOSH_SWEEP)
        fc = WHOOSH_FROM * (WHOOSH_TO / WHOOSH_FROM) ** k   # 지수적으로 상승
        f = 2 * math.sin(math.pi * fc / RATE)
        x = rng.uniform(-1, 1)
        low += f * band
        high = x - low - band / WHOOSH_Q
        band += f * high
        out.append(band * envelope(t, 0.02, 0.07) * WHOOSH_GAIN)
    return out


def chirp(n):
    out = []
    phase = 0.0
    for i in range(n):
        t = i / RATE
        k = min(1.0, t / CHIRP_TIME)
        freq = CHIRP_FROM * (CHIRP_TO / CHIRP_FROM) ** k
        phase += 2 * math.pi * freq / RATE
        out.append(math.sin(phase) * envelope(t, 0.01, 0.05) * CHIRP_GAIN)
    return out


def sparkles(n):
    out = [0.0] * n
    for freq, start in SPARKLES:
        s = int(start * RATE)
        for i in range(s, n):
            t = (i - s) / RATE
            # 기본음 + 약간 어긋난 배음으로 종소리처럼
            v = math.sin(2 * math.pi * freq * t) + 0.35 * math.sin(2 * math.pi * freq * 2.76 * t)
            out[i] += v * envelope(t, 0.003, SPARKLE_DECAY) * SPARKLE_GAIN
    return out


def main():
    n = int(LENGTH * RATE)
    layers = [whoosh(n), chirp(n), sparkles(n)]
    mix = [sum(v) for v in zip(*layers)]

    # 끝 30ms는 서서히 줄여 뚝 끊기지 않게 한다.
    fade = int(0.03 * RATE)
    for i in range(fade):
        mix[n - 1 - i] *= i / fade

    peak = max(abs(v) for v in mix)
    data = b''.join(struct.pack('<h', int(v / peak * PEAK * 32767)) for v in mix)

    path = os.path.join(config.SOUND_DIR, 'swap.wav')
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(data)
    print('saved', path)


if __name__ == '__main__':
    main()
