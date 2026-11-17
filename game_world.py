# 게임 오브젝트를 레이어별로 관리하고, 충돌 그룹을 등록/검사한다.
#
# - 오브젝트 삭제는 즉시 하지 않고 프레임 끝에 일괄 처리한다.
#   (순회 중 리스트 수정으로 인한 오류 방지 - PRD 9장)
# - 충돌 그룹은 'a:b' 형태의 문자열 키로 구분한다.
#   같은 종류끼리의 충돌(예: 'enemy:enemy')은 add_self_collision_group으로 등록한다.

import config
from systems.collision import collide

world = [[] for _ in range(config.LAYER_COUNT)]

collision_pairs = {}     # group -> [a_list, b_list]
self_collision = {}      # group -> obj_list (리스트 안의 모든 쌍을 검사)

_remove_queue = []

show_bb = False          # F1로 바운딩 박스 표시 토글 (디버그용)


# ---------------------------------------------------------------- 오브젝트 관리
def add_object(o, depth):
    world[depth].append(o)


def add_objects(ol, depth):
    world[depth] += ol


def objects_at(depth):
    return world[depth]


def remove_object(o):
    """프레임 끝에 제거되도록 예약한다. 같은 프레임에 여러 번 호출돼도 안전하다."""
    if o not in _remove_queue:
        _remove_queue.append(o)


def _flush_removals():
    for o in _remove_queue:
        for layer in world:
            if o in layer:
                layer.remove(o)
                break
        _remove_collision_object(o)
    _remove_queue.clear()


def update():
    for layer in world:
        for o in layer[:]:
            o.update()
    _flush_removals()


def render():
    for layer in world:
        for o in layer:
            o.draw()


def clear():
    for layer in world:
        layer.clear()
    collision_pairs.clear()
    self_collision.clear()
    _remove_queue.clear()


# ---------------------------------------------------------------- 충돌 관리
def add_collision_pair(group, a, b):
    """group 충돌 그룹에 a쪽, b쪽 오브젝트를 등록한다. None이면 해당 쪽은 등록하지 않는다."""
    if group not in collision_pairs:
        collision_pairs[group] = [[], []]
    if a is not None:
        collision_pairs[group][0].append(a)
    if b is not None:
        collision_pairs[group][1].append(b)


def add_self_collision_group(group, o):
    """같은 그룹 안의 모든 쌍을 서로 검사하는 충돌 그룹에 등록한다. (예: 적-적)"""
    self_collision.setdefault(group, []).append(o)


def _remove_collision_object(o):
    for a_list, b_list in collision_pairs.values():
        if o in a_list:
            a_list.remove(o)
        if o in b_list:
            b_list.remove(o)
    for ol in self_collision.values():
        if o in ol:
            ol.remove(o)


def _is_dead(o):
    return getattr(o, 'dead', False)


def _check_pair(group, a, b):
    # 이번 프레임에 이미 죽은 오브젝트는 검사하지 않는다.
    # 단, 한 쌍 안에서는 a 처리 중 a가 죽더라도 b도 반드시 처리해 피해가 대칭이 되도록 한다.
    if _is_dead(a) or _is_dead(b):
        return
    if collide(a, b):
        a.handle_collision(group, b)
        b.handle_collision(group, a)


def handle_collisions():
    for group, (a_list, b_list) in collision_pairs.items():
        for a in a_list[:]:
            for b in b_list[:]:
                _check_pair(group, a, b)

    for group, ol in self_collision.items():
        ol = ol[:]
        n = len(ol)
        for i in range(n):
            for j in range(i + 1, n):
                _check_pair(group, ol[i], ol[j])
