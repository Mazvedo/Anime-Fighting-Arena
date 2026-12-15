"""Constantes globais do jogo e configurações do usuário (settings.json)."""
import json
import os

GAME_TITLE = "ANIME FIGHTING ARENA"
VERSION = "0.1 (Etapa 1)"

# Resolução interna (pixel art). A janela é redimensionável e a imagem é
# escalada mantendo a proporção 16:9.
INTERNAL_W, INTERNAL_H = 640, 360

# A simulação roda em passo fixo (60 Hz) com acumulador de delta time.
# Isso garante colisões e frame data determinísticos em qualquer FPS.
SIM_HZ = 60
SIM_DT = 1.0 / SIM_HZ
MAX_FRAME_TIME = 0.1          # evita "espiral da morte" se o jogo travar

GROUND_Y = 316                # y (tela) do chão
WALL_MARGIN = 26              # distância mínima das bordas do palco
CAM_MARGIN = 34               # distância mínima das bordas da tela

KI_PER_BAR = 25.0
KI_BARS = 4
MAX_ENERGY = KI_PER_BAR * KI_BARS
KI_CHARGE_RATE = KI_PER_BAR / 1.5  # 1,5 segundo por barra
START_ENERGY = 25.0
ENERGY_REGEN = KI_PER_BAR / 3.0  # 3 segundos por barra
KI_HIT_COOLDOWN = 15          # intervalo minimo em ticks entre ganhos por combate
KI_HIT_MAX = 3.00             # até 12% de uma barra por ganho
KI_HURT_MAX = 1.00            # até 4% de uma barra por ganho
KI_DAMAGE_RATE = 0.025        # ganho de quem recebe dano
KI_DEALT_RATE = 0.050         # dobro do ganho antigo ao causar dano
GUARD_RECOVERY_TICKS = 9       # 150 ms sem defesa depois de sair do hitstun

INPUT_BUFFER = 6              # frames de buffer de botões
DOUBLE_TAP = 14               # frames entre toques para dash
PUSH_FRICTION = 1500.0        # px/s^2 para empurrões
COMBO_SCALE = (1.0, 1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3)
JUGGLE_LIMIT = 3              # golpes no ar antes de ficar imune
KNOCKDOWN_FRAMES = 28
GETUP_FRAMES = 12
GETUP_INVULN = 10
TECH_WINDOW = 9               # janela para escapar de arremesso
INTRO_FRAMES = 95
KO_SLOWMO_FRAMES = 75
ROUND_END_FRAMES = 125
MATCH_END_FRAMES = 115

_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.json")
_DEFAULTS = {
    "fullscreen": False,
    "round_time": 99,
    "rounds_to_win": 2,
    "show_hitboxes": False,
    "volume": 0.7,
    "music_volume": 0.45,
    "gamepad_first_player": 1,
    "gamepad_rumble": True,
    "gamepad_map": {},
}


class UserSettings(dict):
    """Dicionário com persistência simples em JSON."""

    def __init__(self):
        super().__init__(_DEFAULTS)
        try:
            with open(_PATH, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            for key, default in _DEFAULTS.items():
                if key in data and isinstance(data[key], type(default)):
                    self[key] = data[key]
        except (OSError, ValueError):
            pass

    def save(self):
        try:
            with open(_PATH, "w", encoding="utf-8") as fh:
                json.dump(dict(self), fh, indent=2)
        except OSError:
            pass


user = UserSettings()
