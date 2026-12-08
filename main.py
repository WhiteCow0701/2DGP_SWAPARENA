# SWAP ARENA 진입점. 캔버스를 열고 타이틀 모드부터 실행한다.

import os
import sys

# 어느 위치에서 실행하든 프로젝트 루트(exe로 묶었을 때는 exe 폴더) 기준으로 모듈과 리소스를 찾도록 한다.
if getattr(sys, 'frozen', False):
    os.chdir(os.path.dirname(os.path.abspath(sys.executable)))
else:
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    sys.path.insert(0, os.getcwd())

# SDL 기본 오디오 방식(WASAPI)으로는 효과음이 들리지 않는 PC가 있어 DirectSound를 사용한다.
# (pico2d를 import하기 전에 설정해야 한다. 환경 변수로 이미 지정했다면 그 값을 따른다.)
os.environ.setdefault('SDL_AUDIODRIVER', 'directsound')

import pico2d
from pico2d import open_canvas, close_canvas
from sdl2 import SDL_SetWindowTitle

import config
import game_framework
from modes import title_mode


def main():
    open_canvas(config.SCREEN_W, config.SCREEN_H)
    # pico2d는 매 프레임 창 제목을 'Pico2D Canvas ... FPS'로 바꾸므로 끄고 게임 이름을 단다.
    pico2d.pico2d.print_fps = lambda: None
    SDL_SetWindowTitle(pico2d.pico2d.window, config.WINDOW_TITLE.encode('utf-8'))
    game_framework.run(title_mode)
    close_canvas()


if __name__ == '__main__':
    main()
