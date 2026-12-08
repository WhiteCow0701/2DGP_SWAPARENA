# 밸런스 확인용 자동 플레이 봇.
#
# 화면을 그리지 않고 게임 규칙(play_mode와 같은 순서의 갱신, 충돌 처리)만 빠르게 돌려
# 여러 판의 평균 생존 시간, 처치 수, 연쇄 처치 수, 점수를 출력한다.
# 최고 점수 파일, 효과음, 이펙트 이미지는 건드리지 않는다.
#
# 봇: 가까운 적에게서 멀어지고 벽에서 떨어지도록 8방향으로 움직이고,
#     적이 SWAP_DIST 안으로 들어오면 스왑한다. (사람보다 단순하므로 절대값보다 설정 간 비교에 쓴다)
#
# 사용 예:
#   python tools/balance_bot.py                       # 현재 config.py 값으로 24판
#   python tools/balance_bot.py --games 48 --set PLAYER_SIZE=28 --set DASHER_SIZE=34

import argparse
import math
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import config  # noqa: E402

FPS = 60
SWAP_DIST = 70          # 이 거리 안에 적이 있으면 스왑
THREAT_RADIUS = 220     # 이 거리 안의 적만 피한다
WALL_MARGIN = 120       # 벽에서 이 거리 안이면 안쪽으로 밀어낸다


def apply_overrides(pairs):
    for pair in pairs:
        key, value = pair.split('=', 1)
        if not hasattr(config, key):
            raise SystemExit(f'config에 {key}가 없습니다')
        setattr(config, key, type(getattr(config, key))(eval(value)))


def setup_world():
    """play_mode.init과 같은 구성. (배경 이미지는 불러오지 않는다)"""
    import game_world
    from objects.player import Player
    from systems import score
    from systems.spawner import Spawner

    game_world.clear()
    board = score.start()
    player = Player()
    game_world.add_object(player, config.LAYER_PLAYER)
    game_world.add_collision_pair('player:enemy', player, None)
    game_world.add_collision_pair('explosion:player', None, player)

    def register_enemy(enemy):
        game_world.add_collision_pair('player:enemy', None, enemy)
        game_world.add_self_collision_group('enemy:enemy', enemy)
        game_world.add_collision_pair('explosion:enemy', None, enemy)

    return player, Spawner(player, on_spawn=register_enemy), board


def choose_keys(player, enemies):
    """피할 방향을 8방향 키 목록으로 바꾼다."""
    from pico2d import SDLK_LEFT, SDLK_RIGHT, SDLK_UP, SDLK_DOWN
    vx = vy = 0.0
    for e in enemies:
        dx, dy = player.x - e.x, player.y - e.y
        d = math.hypot(dx, dy)
        if 1e-6 < d < THREAT_RADIUS:
            w = 1.0 / (d * d)
            vx += dx / d * w
            vy += dy / d * w
    scale = 1.0 / (THREAT_RADIUS * 60)
    if player.x < WALL_MARGIN:
        vx += scale
    if player.x > config.SCREEN_W - WALL_MARGIN:
        vx -= scale
    if player.y < WALL_MARGIN:
        vy += scale
    if player.y > config.SCREEN_H - WALL_MARGIN:
        vy -= scale
    length = math.hypot(vx, vy)
    if length < 1e-9:
        return []
    keys = []
    if vx / length > 0.38:
        keys.append(SDLK_RIGHT)
    elif vx / length < -0.38:
        keys.append(SDLK_LEFT)
    if vy / length > 0.38:
        keys.append(SDLK_UP)
    elif vy / length < -0.38:
        keys.append(SDLK_DOWN)
    return keys


def play_one(seed, max_time):
    import game_framework
    import game_world

    random.seed(seed)
    game_framework.frame_time = 1 / FPS
    player, spawner, board = setup_world()
    hits = 0
    hp = player.hp
    t = 0.0
    while t < max_time and not player.death_finished:
        enemies = [e for e in game_world.objects_at(config.LAYER_ENEMY) if not e.dead]
        if not player.is_dead:
            keys = choose_keys(player, enemies)
            if keys != player.pressed:
                player.pressed = keys
                player.state_machine.handle_state_event(('MOVE', None) if keys else ('STOP', None))
            if player.can_swap() and any(math.hypot(e.x - player.x, e.y - player.y) < SWAP_DIST
                                         for e in enemies if e.is_on_screen()):
                player.try_swap()
            board.update(game_framework.frame_time)
        spawner.update()
        game_world.update()
        game_world.handle_collisions()
        if player.hp < hp:
            hits += hp - player.hp
            hp = player.hp
        t += game_framework.frame_time
    return board.survive_time, board.kills, board.chain_kills, board.total, hits


def main():
    parser = argparse.ArgumentParser(description='SWAP ARENA 밸런스 확인용 자동 플레이 봇')
    parser.add_argument('--games', type=int, default=24)
    parser.add_argument('--max-time', type=float, default=400)
    parser.add_argument('--set', action='append', default=[], metavar='KEY=VALUE',
                        help='config 값 덮어쓰기 (여러 번 사용 가능)')
    args = parser.parse_args()
    apply_overrides(args.set)

    # 소리와 이펙트는 끈다. (창을 열지 않으므로 불러올 수 없다)
    from systems import resource
    from objects import effect
    resource.play_sound = lambda *a, **k: None
    effect.Effect.spawn = staticmethod(lambda *a, **k: None)

    results = [play_one(seed, args.max_time) for seed in range(args.games)]
    n = len(results)
    avg = [sum(r[i] for r in results) / n for i in range(5)]
    times = sorted(r[0] for r in results)
    print(f'{n}판  ' + ' '.join(args.set))
    print(f'  생존 평균 {avg[0]:.1f}초 (중앙값 {times[n // 2]:.1f}, 최소 {times[0]:.1f}, 최대 {times[-1]:.1f})')
    print(f'  처치 {avg[1]:.1f}  연쇄 처치 {avg[2]:.1f}  점수 {avg[3]:.0f}  받은 피해 {avg[4]:.2f}')


if __name__ == '__main__':
    main()
