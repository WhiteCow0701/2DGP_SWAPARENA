# SWAP ARENA 진입점. 캔버스를 열고 타이틀 모드부터 실행한다.

import os
import sys

# 어느 위치에서 실행하든 프로젝트 루트 기준으로 모듈과 리소스를 찾도록 한다.
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.getcwd())

from pico2d import open_canvas, close_canvas

import config
import game_framework
from modes import title_mode


def main():
    open_canvas(config.SCREEN_W, config.SCREEN_H)
    game_framework.run(title_mode)
    close_canvas()


if __name__ == '__main__':
    main()
