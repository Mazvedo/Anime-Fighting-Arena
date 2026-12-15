"""Testes da simulação (sem pygame). Rode: python tests/test_logic.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from inputs import Controls, NEUTRAL
from match import Match
from characters import load_character
import player as P


class FakeStage:
    width = 1280


def new_match(mode="versus", **kw):
    m = Match(load_character("goku"), load_character("vegeta"), FakeStage(), mode=mode, **kw)
    while m.phase != "fight":
        m.step(NEUTRAL, NEUTRAL)
    return m


def c(left=False, right=False, up=False, down=False, press=(), taps=()):
    return Controls(left, right, up, down, held=press, pressed=press, taps=taps)


def run(m, n, c1=NEUTRAL, c2=NEUTRAL):
    for _ in range(n):
        m.step(c1, c2)


def test_walk_and_bounds():
    m = new_match()
    f0, f1 = m.fighters
    x0 = f0.x
    run(m, 30, c(right=True))
    assert f0.x > x0 and f0.state == P.S_GROUND
    run(m, 600, c(left=True))
    assert f0.x >= m.limits()[0] - 0.01
    # jamais atravessa o oponente
    run(m, 800, c(right=True))
    assert f0.x < f1.x, (f0.x, f1.x)


def test_light_hit_and_block():
    m = new_match()
    f0, f1 = m.fighters
    f0.x, f1.x = 600, 640
    m.step(c(press=("lp",)), NEUTRAL)
    run(m, 12)
    assert f1.health < 1000 and f1.state in (P.S_HIT, P.S_GROUND), f1.health
    # bloqueio: P2 segura "para trás" (P2 olha p/ esquerda, então direita = trás)
    m = new_match()
    f0, f1 = m.fighters
    f0.x, f1.x = 600, 640
    m.step(c(press=("lp",)), c(right=True))
    run(m, 10, NEUTRAL, c(right=True))
    assert f1.health >= 1000 - 3, f1.health   # só chip
    assert f1.stats["blocked"] == 1


def test_single_hit_not_repeated():
    m = new_match()
    f0, f1 = m.fighters
    f0.x, f1.x = 600, 640
    m.step(c(press=("hv",)), NEUTRAL)
    run(m, 40)
    assert f1.stats["blocked"] == 0
    assert f0.stats["hits"] == 1, f0.stats


def test_chain_combo_and_scaling():
    m = new_match()
    f0, f1 = m.fighters
    f0.x, f1.x = 600, 636
    m.step(c(press=("lp",)), NEUTRAL)
    for _ in range(40):
        m.step(c(press=("lk",)) if m.tick % 5 == 0 else NEUTRAL, NEUTRAL)
    assert f0.stats["hits"] >= 2, f0.stats
    assert f0.stats["max_combo"] >= 2


def test_projectile_and_energy():
    m = new_match()
    f0, f1 = m.fighters
    f0.energy = 100
    f0.x, f1.x = 400, 700
    m.step(c(press=("sp",)), NEUTRAL)
    assert f0.energy < 100          # custo cobrado ao iniciar o golpe
    run(m, 120)
    assert f1.health < 1000, f1.health
    assert not m.projectiles


def test_ultimate_needs_meter():
    m = new_match()
    f0, f1 = m.fighters
    f0.energy = 49
    m.step(c(press=("ult",)), NEUTRAL)
    assert f0.state != P.S_ATTACK


def test_throw_and_tech():
    m = new_match()
    f0, f1 = m.fighters
    f0.x, f1.x = 600, 630
    m.step(c(press=("lp", "lk")), NEUTRAL)
    run(m, 8)
    assert f1.state == P.S_THROWN or f1.health < 1000
    run(m, 80)
    assert f1.health <= 1000 - 100
    # tech
    m = new_match()
    f0, f1 = m.fighters
    f0.x, f1.x = 600, 630
    m.step(c(press=("lp", "lk")), NEUTRAL)
    run(m, 6)
    assert f1.state == P.S_THROWN
    m.step(NEUTRAL, c(press=("lp", "lk")))
    run(m, 3)
    assert f1.state != P.S_THROWN and f1.health == 1000


def test_launch_knockdown_getup():
    m = new_match()
    f0, f1 = m.fighters
    f0.x, f1.x = 600, 636
    m.step(c(down=True, press=("hv",)), NEUTRAL)
    seen = set()
    for _ in range(160):
        m.step(c(down=True), NEUTRAL)
        seen.add(f1.state)
    assert P.S_AIRHIT in seen and P.S_KNOCKDOWN in seen and P.S_GETUP in seen, seen
    assert f1.state == P.S_GROUND


def test_jump_and_air_attack():
    m = new_match()
    f0, f1 = m.fighters
    f0.x, f1.x = 500, 800
    m.step(c(up=True), NEUTRAL)
    assert f0.state == P.S_JUMP
    run(m, 10)
    assert f0.alt > 20
    m.step(c(press=("lk",)), NEUTRAL)
    assert f0.state == P.S_ATTACK
    run(m, 120)
    assert f0.alt == 0 and f0.state == P.S_GROUND


def test_teleport_and_invuln():
    m = new_match()
    f0, f1 = m.fighters
    f0.energy = 100
    f0.x, f1.x = 500, 700
    m.step(c(press=("sk",)), NEUTRAL)
    run(m, 12)
    assert f0.x > f1.x and f0.facing == -1, (f0.x, f1.x)


def test_ko_rounds_and_match():
    m = new_match()
    f0, f1 = m.fighters
    for rnd in range(2):
        f1.health = 5
        f0.x, f1.x = 600, 630
        m.step(c(press=("lp",)), NEUTRAL)
        run(m, 400)
        if not m.over:
            assert m.phase in ("ko", "round_end", "intro", "fight"), m.phase
        f0, f1 = m.fighters
        for _ in range(800):
            if m.phase == "fight":
                break
            m.step(NEUTRAL, NEUTRAL)
    assert m.over and m.winner == 0 and m.wins == [2, 0], (m.over, m.winner, m.wins)


def test_time_over_draw():
    m = new_match(round_time=2)
    run(m, 200)
    assert m.round_result == ("time", None)
    assert m.wins == [1, 1]


def test_training_mode():
    m = new_match(mode="training")
    f0, f1 = m.fighters
    f0.x, f1.x = 600, 630
    for _ in range(100):
        m.step(c(press=("hv",)) if m.tick % 20 == 0 else NEUTRAL, NEUTRAL)
    run(m, 200)
    assert f1.health == 1000 and m.phase == "fight"


def test_hitbox_data_sane():
    for cid in ("goku", "vegeta", "luffy"):
        d = load_character(cid)
        for slot, mv in d.moves.items():
            assert mv.slot == slot
            assert mv.total > 0
            assert mv.hitbox or mv.projectile or mv.is_throw, slot
            for b in mv.cancels:
                assert b in ("lp", "lk", "hv", "f_hv", "cr_lp", "cr_lk", "cr_hv", "air_lp", "air_lk", "air_hv", "air_d_hv", "sp", "f_sp", "cr_sp", "air_sp", "sk", "f_sk", "air_sk", "ult", "cr_ult", "f_ult", "air_ult", "sk_ult", "sp_ult")




def test_luffy_elastic_moveset():
    m = Match(load_character("luffy"), load_character("goku"), FakeStage(), mode="versus")
    while m.phase != "fight":
        m.step(NEUTRAL, NEUTRAL)
    f0, f1 = m.fighters
    f0.energy = 100
    # Luffy acerta Gomu Gomu no Pistol a longa distância (135px de distância)
    f0.x, f1.x = 500, 635
    m.step(c(press=("sp",)), NEUTRAL)
    run(m, 20)
    assert f1.health < 1000, f"Luffy Pistol deveria acertar a longa distância! HP={f1.health}"




def test_luffy_red_hawk_and_combos():
    m = Match(load_character("luffy"), load_character("vegeta"), FakeStage(), mode="versus")
    while m.phase != "fight":
        m.step(NEUTRAL, NEUTRAL)
    f0, f1 = m.fighters
    f0.energy = 100
    f0.x, f1.x = 500, 560
    # Red Hawk (Frente + Especial)
    m.step(c(right=True, press=("sp",)), NEUTRAL)
    run(m, 30)
    assert f1.health < 1000, f"Red Hawk deveria causar dano! HP={f1.health}"


def test_goku_and_vegeta_new_moves():
    # Goku Kaioken Attack (f_sp) e Genki Dama (cr_ult)
    m = new_match()
    f0, f1 = m.fighters
    f0.energy = 100
    f0.x, f1.x = 500, 560
    m.step(c(right=True, press=("sp",)), NEUTRAL)
    run(m, 35)
    assert f1.health < 1000, "Kaioken Attack do Goku falhou"

    # Vegeta Final Impact (f_sp) e Atomic Blast (f_sk)
    m2 = new_match()
    g, v = m2.fighters
    v.energy = 100
    g.x, v.x = 500, 560
    m2.step(NEUTRAL, c(left=True, press=("sk",)))
    run(m2, 30)
    assert g.health < 1000, "Atomic Blast do Vegeta falhou"




def test_continuous_beam_ultimates():
    # Goku Super Kamehameha (L) como rajada contínua multi-hit atravessando a tela
    m = new_match()
    g, v = m.fighters
    g.energy = 100
    g.x, v.x = 380, 760  # 380px de distância!
    m.step(c(press=("ult",)), NEUTRAL)
    run(m, 125)
    assert v.health <= 750, f"Super Kamehameha contínuo deveria causar dano massivo multi-hit! HP={v.health}"
    assert g.stats["hits"] >= 5, f"Super Kamehameha deveria acertar múltiplos hits contínuos! hits={g.stats['hits']}"

    # Vegeta Final Flash (L) como rajada contínua multi-hit
    m2 = new_match()
    g2, v2 = m2.fighters
    v2.energy = 100
    g2.x, v2.x = 380, 760
    m2.step(NEUTRAL, c(press=("ult",)))
    run(m2, 125)
    assert g2.health <= 750, f"Final Flash contínuo deveria causar dano massivo multi-hit! HP={g2.health}"
    assert v2.stats["hits"] >= 5, f"Final Flash deveria acertar múltiplos hits contínuos! hits={v2.stats['hits']}"




def test_ultimate_variations_all_characters():
    # 1) Goku: Pulo + L -> Super Genki Dama Gigante (air_ult)
    m = new_match()
    g, v = m.fighters
    g.energy = 100
    g.x, v.x = 450, 620
    m.step(c(up=True), NEUTRAL)
    run(m, 10)
    m.step(c(press=("ult",)), NEUTRAL)
    assert g.move and g.move.name == "Super Genki Dama Gigante", g.move.name if g.move else None
    run(m, 95)
    assert v.health <= 700, f"Super Genki Dama Gigante falhou: HP={v.health}"

    # 2) Goku: O + L juntos -> Kamehameha Instantâneo nas costas do inimigo (sk_ult)
    m2 = new_match()
    g2, v2 = m2.fighters
    g2.energy = 100
    g2.x, v2.x = 400, 720
    m2.step(c(press=("sk", "ult")), NEUTRAL)
    assert g2.move and g2.move.name == "Kamehameha Instantâneo", g2.move.name if g2.move else None
    run(m2, 125)
    assert g2.x > v2.x and g2.facing == -1, (g2.x, v2.x, g2.facing)
    assert v2.health <= 720, f"Kamehameha Instantâneo falhou: HP={v2.health}"

    # 3) Vegeta: O + L juntos -> Final Flash Instantâneo nas costas (sk_ult)
    m3 = new_match()
    g3, v3 = m3.fighters
    v3.energy = 100
    g3.x, v3.x = 400, 720
    m3.step(NEUTRAL, c(press=("sk", "ult")))
    assert v3.move and v3.move.name == "Final Flash Instantâneo"
    run(m3, 125)
    assert v3.x < g3.x and v3.facing == 1
    assert g3.health <= 720, f"Final Flash Instantâneo falhou: HP={g3.health}"

    # 4) Luffy: O + L juntos -> Gomu Gomu no King Kong Gun (sk_ult) e Pulo + L -> Bajrang Gun (air_ult)
    m4 = Match(load_character("luffy"), load_character("vegeta"), FakeStage(), mode="versus")
    while m4.phase != "fight":
        m4.step(NEUTRAL, NEUTRAL)
    lf, vg = m4.fighters
    lf.energy = 100
    lf.x, vg.x = 450, 620
    m4.step(c(press=("sk", "ult")), NEUTRAL)
    assert lf.move and lf.move.name == "Gomu Gomu no King Kong Gun"
    run(m4, 75)
    assert vg.health <= 720, f"King Kong Gun falhou: HP={vg.health}"




def test_goku_genki_dama_hover_and_homing():
    m = new_match()
    g, v = m.fighters
    g.energy = 100
    g.x, v.x = 400, 700
    m.step(c(up=True), NEUTRAL)
    run(m, 10)
    m.step(c(press=("ult",)), NEUTRAL)
    assert g.move and g.move.hover_air
    alt_at_start = g.alt
    # Durante a execução aérea, o Goku deve permanecer suspenso/parado no ar
    run(m, 35)
    assert abs(g.alt - alt_at_start) < 2.0, f"Goku deveria ficar parado no ar! alt0={alt_at_start}, alt_now={g.alt}"
    # Movimenta o Vegeta para cima (pulando) e verifica que a Genki Dama teleguiada persegue e acerta!
    for _ in range(110):
        m.step(NEUTRAL, c(up=True) if m.tick % 35 == 0 else NEUTRAL)
    assert v.health < 1000, f"Genki Dama teleguiada deveria acertar o oponente! HP={v.health}"


if __name__ == "__main__":
    n = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            n += 1
            print("ok", name)
    print(n, "testes passaram")
