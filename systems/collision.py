# AABB(축 정렬 바운딩 박스) 충돌 판정.
# 모든 충돌 대상은 get_bb()로 (left, bottom, right, top)을 돌려준다.


def aabb_overlap(bb_a, bb_b):
    """두 사각형 (left, bottom, right, top)이 겹치면 True. 변이 맞닿기만 한 경우는 겹치지 않은 것으로 본다."""
    la, ba, ra, ta = bb_a
    lb, bb, rb, tb = bb_b
    if la >= rb or ra <= lb:
        return False
    if ba >= tb or ta <= bb:
        return False
    return True


def collide(a, b):
    return aabb_overlap(a.get_bb(), b.get_bb())


def rect_around(x, y, half):
    """중심 (x, y)와 반경 half로 사각형 범위를 만든다. (폭발 범위 판정 등에 사용)"""
    return x - half, y - half, x + half, y + half
