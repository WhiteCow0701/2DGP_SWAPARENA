# 게임 오브젝트를 레이어별로 관리한다.
#
# - 오브젝트 삭제는 즉시 하지 않고 프레임 끝에 일괄 처리한다.
#   (순회 중 리스트 수정으로 인한 오류 방지 - PRD 9장)

import config

world = [[] for _ in range(config.LAYER_COUNT)]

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
    _remove_queue.clear()
