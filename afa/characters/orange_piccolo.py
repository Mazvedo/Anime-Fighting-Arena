"""Orange Piccolo - Forma gigante/imponente do Piccolo com mais vida, mais dano, velocidade reduzida e rastro amarelo."""
import copy
from characters import piccolo as _piccolo_mod
from characters.base import CharacterData


def build():
    base_pc = _piccolo_mod.build()
    moves = {}
    for slot, mv in base_pc.moves.items():
        m_copy = copy.copy(mv)
        if getattr(m_copy, "damage", 0) and m_copy.damage < 9000:
            m_copy.damage = int(round(m_copy.damage * 1.28))
        if getattr(m_copy, "projectile", None) is not None:
            p_copy = copy.copy(m_copy.projectile)
            if getattr(p_copy, "damage", 0) and p_copy.damage < 9000:
                p_copy.damage = int(round(p_copy.damage * 1.28))
            m_copy.projectile = p_copy
        # Sobe um pouco a origem do Makankosappo para acompanhar a altura maior do Orange Piccolo
        if m_copy.projectile is not None and ("Special Beam Cannon" in getattr(m_copy.projectile, "name", "") or "Makankosappo" in getattr(m_copy.projectile, "name", "")):
            sx_p, sy_p = m_copy.projectile.spawn
            m_copy.projectile.spawn = (sx_p, sy_p + 14)
        # Golpes corpo a corpo (sem projétil) soltam rastro amarelo e poeira ao acertar
        if getattr(m_copy, "projectile", None) is None:
            m_copy.melee_yellow_trail = True
            m_copy.orange_piccolo_dust_on_hit = True
        moves[slot] = m_copy

    poses = {}
    for k_p, v_p in base_pc.poses.items():
        poses[k_p] = [dict(d, body_scale=1.22, orange_piccolo_trail=True) for d in v_p]

    rig = dict(base_pc.rig)
    rig.update(
        skin=(236, 152, 34),
        hair=(236, 152, 34),
        orange_piccolo_attire=True,
        torso=(84, 34, 128),
        under=(236, 152, 34),
        belt=(28, 26, 36),
        arm_up=(236, 152, 34),
        arm_lo=(236, 152, 34),
        leg_up=(84, 34, 128),
        leg_lo=(84, 34, 128),
        boot=(132, 112, 62),
        aura=(255, 185, 42),
        scale=1.22,
        canvas_w=320,
    )

    return CharacterData(
        id="orange_piccolo",
        name="Orange Piccolo",
        anime="Dragon Ball Super",
        title="Guerreiro Namekuseijin · Forma Laranja",
        accent=(246, 166, 38),
        moves=moves,
        rig=rig,
        poses=poses,
        walk_speed=int(round(base_pc.walk_speed * 0.84)),
        back_speed=int(round(base_pc.back_speed * 0.84)),
        dash_speed=int(round(base_pc.dash_speed * 0.88)),
        jump_velocity=int(round(base_pc.jump_velocity * 0.96)),
        max_health=2150,
    )
