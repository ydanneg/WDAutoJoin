"""Send a click across several game frames without blocking the UI loop."""
import ctypes
from time import monotonic

from .build_config import BUTTON_HOLD_MS, MOVE_SETTLE_MS, RELEASE_SETTLE_MS
from .localization import tr


class MouseInput(ctypes.Structure):
    _fields_ = [("dx", ctypes.c_int32), ("dy", ctypes.c_int32),
                ("mouseData", ctypes.c_uint32), ("dwFlags", ctypes.c_uint32),
                ("time", ctypes.c_uint32), ("dwExtraInfo", ctypes.c_size_t)]


class Input(ctypes.Structure):
    # MOUSEINPUT is the largest member of the Win32 INPUT union.
    _fields_ = [("type", ctypes.c_uint32), ("mi", MouseInput)]


def mouse_button_sender(user32):
    send_input = user32.SendInput
    send_input.argtypes = (ctypes.c_uint32, ctypes.POINTER(Input), ctypes.c_int)
    send_input.restype = ctypes.c_uint32

    def send(down):
        event = Input(0, MouseInput(0, 0, 0, 0x0002 if down else 0x0004, 0, 0))
        if send_input(1, ctypes.byref(event), ctypes.sizeof(event)) != 1:
            raise RuntimeError(tr("input_rejected"))

    return send


class JoinClick:
    def __init__(self, get_position, move, button, clock=None):
        self.get_position, self.move, self.button = get_position, move, button
        self.clock = monotonic if clock is None else clock
        self.phase = None
        self.previous = None
        self.deadline = 0.0

    @property
    def active(self):
        return self.phase is not None

    def start(self, target):
        if self.active:
            raise RuntimeError(tr("click_in_progress"))
        self.previous = self.get_position()
        self.phase = "moving"
        self.move(target)
        self.deadline = self.clock() + MOVE_SETTLE_MS / 1000
        # A zero settle time must press in this callback, not the next poll.
        self.advance()

    def advance(self):
        """Return True exactly when a complete press/release was sent."""
        now = self.clock()
        if not self.active or now < self.deadline:
            return False
        if self.phase == "moving":
            self.button(True)
            self.phase = "pressed"
            self.deadline = now + BUTTON_HOLD_MS / 1000
        elif self.phase == "pressed":
            self.button(False)
            self.phase = "released"
            self.deadline = now + RELEASE_SETTLE_MS / 1000
            return True
        else:
            self.cancel()
        return False

    def cancel(self):
        phase, previous = self.phase, self.previous
        self.phase = self.previous = None
        try:
            if phase == "pressed":
                self.button(False)
        finally:
            if previous is not None:
                self.move(previous)
