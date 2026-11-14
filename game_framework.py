# 모드(타이틀 / 플레이 / 게임오버) 전환과 메인 루프.
# 각 모드는 init, finish, handle_events, update, draw 함수를 가진 모듈이다.

import time

import config

running = False
stack = []
frame_time = 0.0  # 직전 프레임에 걸린 시간(초). 모든 이동/타이머는 이 값을 기준으로 한다.


def change_mode(mode):
    """현재 모드를 끝내고 새 모드로 교체한다."""
    if stack:
        stack[-1].finish()
        stack.pop()
    stack.append(mode)
    mode.init()


def push_mode(mode):
    """현재 모드를 유지한 채 새 모드를 위에 올린다. (일시정지 등 확장용)"""
    if stack and hasattr(stack[-1], 'pause'):
        stack[-1].pause()
    stack.append(mode)
    mode.init()


def pop_mode():
    """맨 위 모드를 끝내고 아래 모드로 돌아간다."""
    if stack:
        stack[-1].finish()
        stack.pop()
    if stack and hasattr(stack[-1], 'resume'):
        stack[-1].resume()


def quit():
    global running
    running = False


def run(start_mode):
    global running, frame_time

    running = True
    stack.clear()
    stack.append(start_mode)
    start_mode.init()

    current_time = time.time()
    while running:
        mode = stack[-1]
        mode.handle_events()
        if not running:
            break
        mode.update()
        stack[-1].draw()  # update 중에 모드가 바뀌었을 수 있으므로 다시 가져온다.

        now = time.time()
        frame_time = min(now - current_time, config.FRAME_TIME_MAX)
        current_time = now

    while stack:
        stack[-1].finish()
        stack.pop()
