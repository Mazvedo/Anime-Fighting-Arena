"""Snapshot de entrada de um jogador por tick de simulação (sem pygame)."""

BUTTONS = ("lp", "lk", "hv", "sp", "sk", "ult")
DIRECTIONS = ("left", "right", "up", "down")


class Controls:
    """left/right/up/down: direções seguradas.
    pressed: botões apertados neste tick. taps: direções apertadas neste tick."""
    __slots__ = ("left", "right", "up", "down", "held", "pressed", "taps", "guard", "dash", "charge")

    def __init__(self, left=False, right=False, up=False, down=False,
                 held=(), pressed=(), taps=(), guard=False, dash=False, charge=False):
        self.left, self.right, self.up, self.down = left, right, up, down
        self.held = frozenset(held)
        self.pressed = frozenset(pressed)
        self.taps = frozenset(taps)
        self.guard, self.dash = bool(guard), bool(dash)
        self.charge = bool(charge)


NEUTRAL = Controls()


class ChargeChord:
    """Resolve a two-button hold before sending individual attack taps.
    A three-tick grace period accepts slightly staggered button presses.
    """
    def __init__(self, a, b):
        self.buttons = {a, b}
        self.waiting = {}
        self.latched = False

    def clear(self):
        self.waiting.clear()
        self.latched = False

    def consume(self, held, pressed, dedicated=False, bypass=False):
        held, pressed = set(held), set(pressed)
        both = self.buttons <= held
        if both or dedicated:
            self.latched = True
            self.waiting.clear()
            return held-self.buttons, pressed-self.buttons, True
        if self.latched:
            if not (held & self.buttons): self.latched = False
            return held-self.buttons, pressed-self.buttons, False
        for btn in pressed & self.buttons: self.waiting[btn] = 3
        pressed -= self.buttons
        for btn in list(self.waiting):
            self.waiting[btn] -= 1
            if bypass or btn not in held or self.waiting[btn] <= 0:
                pressed.add(btn); del self.waiting[btn]
        # Held attacks stay suppressed until their tap is dispatched.
        return held-set(self.waiting), pressed, False
