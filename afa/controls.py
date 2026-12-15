"""Teclado -> Controls (por tick) e ações de menu. Gamepad: gamepads.py."""
import pygame

from inputs import Controls, BUTTONS, ChargeChord

K = pygame
KEYMAP_P1 = {
    "left": [K.K_a], "right": [K.K_d], "up": [K.K_w], "down": [K.K_s],
    "charge": [K.K_SPACE],
    "lp": [K.K_j], "lk": [K.K_k], "hv": [K.K_u], "sp": [K.K_i], "sk": [K.K_o], "ult": [K.K_l],
}
KEYMAP_P2 = {
    "left": [K.K_LEFT], "right": [K.K_RIGHT], "up": [K.K_UP], "down": [K.K_DOWN],
    "charge": [K.K_RCTRL],
    "lp": [K.K_KP1, K.K_COMMA], "lk": [K.K_KP2, K.K_PERIOD], "hv": [K.K_KP4, K.K_SLASH],
    "sp": [K.K_KP5, K.K_SEMICOLON], "sk": [K.K_KP6, K.K_QUOTE], "ult": [K.K_KP3, K.K_RSHIFT],
}
DIRS = ("left", "right", "up", "down")


class KeyboardController:
    """Acumula toques entre ticks para nunca perder um botão apertado."""

    def __init__(self, keymap):
        self.map = keymap
        self.rev = {}
        for name, keys in keymap.items():
            for k in keys:
                self.rev[k] = name
        self.pending = set()
        self.chord = ChargeChord("lp", "hv")

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            name = self.rev.get(event.key)
            if name:
                self.pending.add(name)

    def consume(self):
        keys = pygame.key.get_pressed()
        held = {n for n, ks in self.map.items() if any(keys[k] for k in ks)}
        taps, self.pending = self.pending, set()
        held, taps, charge = self.chord.consume(held, taps, dedicated="charge" in held, bypass=bool((held | taps) & {"lk", "ult"}))
        pressed = [b for b in BUTTONS if b in taps]
        tapped = [d for d in DIRS if d in taps]
        down = held | set(tapped)
        return Controls(left="left" in down, right="right" in down, up="up" in down,
                        down="down" in down, held=[b for b in BUTTONS if b in held],
                        pressed=pressed, taps=tapped, charge=charge)


def menu_action(event):
    """Converte KEYDOWN em (jogador, ação). jogador 0 = qualquer um.
    Ações: up, down, left, right, confirm, back, skin."""
    from gamepads import MENU_EVENT
    if event.type == MENU_EVENT:
        return (event.player, "confirm" if event.action == "pause" else event.action)
    if event.type != pygame.KEYDOWN:
        return None
    k = event.key
    table = {
        K.K_w: (1, "up"), K.K_s: (1, "down"), K.K_a: (1, "left"), K.K_d: (1, "right"),
        K.K_j: (1, "confirm"), K.K_k: (1, "back"), K.K_u: (1, "skin"),
        K.K_UP: (2, "up"), K.K_DOWN: (2, "down"), K.K_LEFT: (2, "left"), K.K_RIGHT: (2, "right"),
        K.K_KP1: (2, "confirm"), K.K_COMMA: (2, "confirm"),
        K.K_KP2: (2, "back"), K.K_PERIOD: (2, "back"),
        K.K_KP4: (2, "skin"), K.K_SLASH: (2, "skin"),
        K.K_RETURN: (0, "confirm"), K.K_KP_ENTER: (0, "confirm"), K.K_SPACE: (0, "confirm"),
        K.K_ESCAPE: (0, "back"), K.K_BACKSPACE: (0, "back"),
    }
    return table.get(k)
