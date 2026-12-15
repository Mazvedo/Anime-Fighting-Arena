"""Adult Naruto: selectable alternate skin with a separately enhanced kit."""
from copy import deepcopy
from characters.naruto import build as base_build


def build():
    c=base_build()
    c.id='naruto_adulto'; c.name='Naruto (Adulto)'; c.title='Sétimo Hokage'
    c.rig.update(naruto_adult_sprite=True,scale=1.08,canvas_w=240,hair=(250,218,79))
    c.walk_speed=208; c.back_speed=166; c.dash_speed=575; c.jump_velocity=510
    c.stand_h=84
    return c


def upgrade(c):
    # Called AFTER the normal skin copy and arcade balancing. No shared mutation.
    c.moves=deepcopy(c.moves); c.poses=deepcopy(c.poses)
    c.max_health=2850  # two bars -> 5700
    for slot,m in c.moves.items():
        name=m.name.casefold().replace(' ','')
        is_rasen='rasen' in name or (m.projectile is not None and 'rasen' in m.projectile.name.casefold().replace(' ',''))
        if m.spawn_clone:
            m.clone_count=min(9,max(3,m.clone_count*2+1))
        if m.naruto_taju_barrage:
            m.clone_count=9
        if is_rasen:
            m.damage=round(m.damage*1.35)
            if m.damage and m.hitbox:
                x,y,w,h=m.hitbox;m.hitbox=(x,y+round(h*.18),round(w*1.35),round(h*1.4))
            if m.projectile:
                p=m.projectile;p.size=tuple(round(v*1.45) for v in p.size);p.damage=round(p.damage*1.35);p.speed*=1.18;p.power+=2
        if m.move_vx:m.move_vx*=1.3
    for slot,keys in c.poses.items():
        for p in keys:
            if p.get('hand_rasengan'):p['hand_rasengan']*=1.65
    # Rasenrengan has two distinct chakra spheres and a dedicated pose arc.
    c.poses['f_ult']=[dict(lean=-9,arm_f=(44,145),arm_b=(-30,145),hand_rasengan=7,adult_dual=True),
        dict(lean=8,arm_f=(80,111),arm_b=(65,137),hand_rasengan=16,adult_dual=True),
        dict(lean=23,arm_f=(94,90),arm_b=(82,90),hand_rasengan=18,adult_dual=True),
        dict(lean=9,arm_f=(44,137),arm_b=(-25,90),hand_rasengan=0,adult_dual=False)]
    return c
