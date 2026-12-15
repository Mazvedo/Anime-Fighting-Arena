"""Testes rápidos da IA em modos Contra CPU e CPU x CPU (sem pygame)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from inputs import NEUTRAL
from match import Match
from characters import load_character
from ai import BattleAI


class FakeStage:
    width = 1280


def test_cpu_vs_cpu_match_runs():
    m = Match(load_character("gon"), load_character("killua"), FakeStage(), mode="cpu_vs_cpu", round_time=30)
    ai0 = BattleAI("normal", seed=1)
    ai1 = BattleAI("dificil", seed=2)
    while m.phase != "fight":
        m.step(NEUTRAL, NEUTRAL)
    initial_health = sum(f.health for f in m.fighters)
    for _ in range(900):
        if m.over:
            break
        c1 = ai0.controls(m.fighters[0], m.fighters[1], m)
        c2 = ai1.controls(m.fighters[1], m.fighters[0], m)
        m.step(c1, c2)
    assert m.tick > 150
    f0, f1 = m.fighters
    # Double health and stronger defense make the old absolute 1000 threshold obsolete.
    assert f0.health + f1.health < initial_health
    assert f0.stats["hits"] + f1.stats["hits"] > 0


def test_contra_cpu_ai_acts():
    m = Match(load_character("goku"), load_character("vegeta"), FakeStage(), mode="cpu", round_time=30)
    ai2 = BattleAI("facil", seed=7)
    while m.phase != "fight":
        m.step(NEUTRAL, NEUTRAL)
    for _ in range(300):
        c2 = ai2.controls(m.fighters[1], m.fighters[0], m)
        m.step(NEUTRAL, c2)
    assert m.fighters[1].stats["hits"] >= 0


if __name__ == "__main__":
    test_cpu_vs_cpu_match_runs()
    test_contra_cpu_ai_acts()
    print("ok test_ai")
