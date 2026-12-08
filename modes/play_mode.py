# 플레이 화면: 게임 월드 생성, 갱신, 그리기.
# ESC를 누르면 일시정지 메뉴(pause_mode)를 위에 올리고, 그동안 이 모드는 멈춘다.

from pico2d import *
from sdl2.sdlmixer import Mix_Pause, Mix_Resume

import config
import game_framework
import game_world
from systems import hud, score
from objects.background import Background
from objects.player import Player
from systems.spawner import Spawner

player = None
spawner = None
score_board = None   # 이번 판의 점수 (systems.score.Score)
high_score = 0       # 이번 판을 시작할 때의 최고 점수 (HUD 표시용)
elapsed_time = 0.0   # 플레이 경과 시간(초)


def init():
    global player, spawner, score_board, high_score, elapsed_time
    elapsed_time = 0.0
    game_world.clear()
    score_board = score.start()
    high_score = score.load_high_score()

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
    score.current = None   # 게임오버 화면에서 쓸 수 있도록 score_board는 남겨 둔다.
    player = None
    spawner = None


def pause():
    """일시정지 메뉴가 위에 올라올 때. 재생 중인 효과음도 멈춘다."""
    Mix_Pause(-1)


def resume():
    """일시정지 메뉴에서 돌아올 때. 멈춘 사이에 바뀐 방향키 상태를 다시 읽는다."""
    Mix_Resume(-1)
    if player is not None:
        player.sync_pressed_keys()


def handle_events():
    from modes import pause_mode

    for event in get_events():
        if event.type == SDL_QUIT:
            game_framework.quit()
        elif event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE:
            game_framework.push_mode(pause_mode)
            break   # 남은 입력은 일시정지 메뉴가 받는다.
        elif event.type == SDL_KEYDOWN and event.key == SDLK_F1:
            game_world.show_bb = not game_world.show_bb
        else:
            player.handle_event(event)


def update():
    global elapsed_time
    elapsed_time += game_framework.frame_time
    if not player.is_dead:
        score_board.update(game_framework.frame_time)   # 생존 점수는 살아 있는 동안만
    spawner.update()
    game_world.update()
    game_world.handle_collisions()

    # 사망 연출이 끝나면 게임오버. 충돌 순회 도중 월드를 비우지 않도록 갱신이 모두 끝난 뒤 전환한다.
    if player.death_finished:
        game_over()


def draw():
    clear_canvas()
    draw_scene()
    update_canvas()


def draw_scene():
    """게임 월드와 HUD를 그린다. (일시정지 화면이 배경으로도 쓴다)"""
    game_world.render()
    hud.draw(player, score_board, high_score, elapsed_time)


def game_over():
    """게임오버 모드로 전환한다."""
    from modes import gameover_mode
    game_framework.change_mode(gameover_mode)
