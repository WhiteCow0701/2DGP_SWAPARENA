# 플레이 화면: 게임 월드 생성, 갱신, 그리기.

from pico2d import *

import config
import game_framework
import game_world
from systems import resource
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

    game_world.add_collision_pair('player:enemy', player, None)
    game_world.add_collision_pair('explosion:player', None, player)
    spawner = Spawner(player, on_spawn=register_enemy)


def register_enemy(enemy):
    """새로 생성된 적을 충돌 그룹에 등록한다."""
    game_world.add_collision_pair('player:enemy', None, enemy)
    game_world.add_self_collision_group('enemy:enemy', enemy)
    game_world.add_collision_pair('explosion:enemy', None, enemy)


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
    game_world.handle_collisions()

    # 사망 연출이 끝나면 게임오버. 충돌 순회 도중 월드를 비우지 않도록 갱신이 모두 끝난 뒤 전환한다.
    if player.death_finished:
        game_over()


def draw():
    clear_canvas()
    game_world.render()
    draw_hud()
    update_canvas()


def draw_hud():
    """임시 HUD: 체력, 생존 시간, 스왑 상태. (정식 UI는 3주차)"""
    font = resource.get_font(20)
    top = config.SCREEN_H - 24
    font.draw(16, top, f'HP    {player.hp} / {config.PLAYER_HP}', (255, 120, 120))
    font.draw(16, top - 28, f'TIME  {elapsed_time:6.1f}', (230, 230, 240))
    if player.can_swap():
        font.draw(16, top - 56, 'SWAP  READY', (255, 220, 90))
    else:
        font.draw(16, top - 56, f'SWAP  {player.swap_cooldown:.1f}s', (140, 170, 220))


def game_over():
    """게임오버 모드로 전환한다."""
    from modes import gameover_mode
    game_framework.change_mode(gameover_mode)
