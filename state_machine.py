# 상태 패턴 공용 클래스.
#
# 상태 객체는 enter(e), exit(e), do(), draw() 메서드를 가진다.
# 이벤트는 (종류, 값) 튜플이며, 전이 테이블은 다음과 같은 형태이다.
#   { 현재상태: { 이벤트검사함수: 다음상태, ... }, ... }


# ---------------------------------------------------------------- 공용 이벤트 검사 함수
def start_event(e):
    return e[0] == 'START'


def time_out(e):
    return e[0] == 'TIME_OUT'


def move_event(e):
    return e[0] == 'MOVE'


def stop_event(e):
    return e[0] == 'STOP'


class StateMachine:
    def __init__(self, start_state, transitions):
        self.cur_state = start_state
        self.transitions = transitions
        self.cur_state.enter(('START', None))

    def update(self):
        self.cur_state.do()

    def draw(self):
        self.cur_state.draw()

    def handle_state_event(self, state_event):
        """이벤트에 맞는 전이가 있으면 상태를 바꾸고 True, 없으면 False를 돌려준다."""
        for check_event, next_state in self.transitions.get(self.cur_state, {}).items():
            if check_event(state_event):
                self.cur_state.exit(state_event)
                self.cur_state = next_state
                self.cur_state.enter(state_event)
                return True
        return False
