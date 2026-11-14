# 플레이 화면: 게임 월드 생성, 갱신, 그리기.

from pico2d import *

import config
import game_framework
import game_world
from objects.background import Background
from objects.player import Player
from systems.spawner import Spawner

player = None
spawner = None
elapsed_time = 0.0   # 플레이 경과 시간(초)


def init():
    global player, spawner, elapsed_time
    elapsed_time = 0.0
    game_world.clear()

    game_world.add_object(Background(), config.LAYER_BACKGROUND)

    player = Player()
    game_world.add_object(player, config.LAYER_PLAYER)

    spawner = Spawner(player)


def finish():
    global player, spawner
    game_world.clear()
    player = None
    spawner = None


def handle_events():
    for event in get_events():
        if event.type == SDL_QUIT:
            game_framework.quit()
        elif event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE:
            game_framework.quit()
        elif event.type == SDL_KEYDOWN and event.key == SDLK_F1:
            game_world.show_bb = not game_world.show_bb
        else:
            player.handle_event(event)


def update():
    global elapsed_time
    elapsed_time += game_framework.frame_time
    spawner.update()
    game_world.update()


def draw():
    clear_canvas()
    game_world.render()
    update_canvas()


def game_over():
    """게임오버 모드로 전환한다."""
    from modes import gameover_mode
    game_framework.change_mode(gameover_mode)
