"""Hantengu: four emotion avatars, one shared arcade fighter."""
from dataclasses import replace
from attacks import AttackData
from characters.base import CharacterData
from characters.akaza import GUARD, POSE, mix
import math
FORMS=('sekido','aizetsu','karaku','urogi')
COLORS={'sekido':(69,190,255),'aizetsu':(255,68,77),'karaku':(99,234,129),'urogi':(255,207,85)}
# name, avatar, VFX, impacts, interval, startup, damage, cost, advance, animation
DATA={
'lp':('Sekido: bastão','sekido','flash',1,5,5,50,0,0,'jab'),
'lk':('Aizetsu: corte lunar','aizetsu','arc',1,5,6,60,0,0,'cross'),
'hv':('Karaku: vendaval curto','karaku','wind',3,5,8,38,0,100,'palm cross'),
'sp':('Sekido: relâmpago','sekido','bolt',5,5,9,34,25,0,'focus rise'),
'sk':('Karaku: rajada de vento','karaku','wind',5,5,10,34,25,0,'open palm'),
'ult':('Sekido: pilares de trovão','sekido','pillars',12,4,14,23,50,0,'focus rise slam'),
'f_lp':('Aizetsu: avanço espectral','aizetsu','dash',2,5,5,40,0,180,'dash cross'),
'f_lk':('Karaku: giro do leque','karaku','wind',2,5,6,40,0,100,'cross palm'),
'f_hv':('Urogi: impulso alado','urogi','dash',4,4,7,34,0,230,'dash open'),
'f_sp':('Aizetsu: rajada carmesim','aizetsu','wave',9,4,9,23,25,0,'palm cross'),
'f_sk':('Urogi: grito ressonante','urogi','sonic',6,5,10,30,25,0,'open focus'),
'f_ult':('Karaku: vendaval colossal','karaku','storm',14,4,14,20,50,0,'open palm cross'),
'cr_lp':('Sekido: varredura','sekido','flash',1,5,5,49,0,0,'low'),
'cr_lk':('Aizetsu: arco baixo','aizetsu','arc',1,5,6,59,0,0,'low'),
'cr_hv':('Sekido: descarga ascendente','sekido','bolt',3,5,8,39,0,0,'rise'),
'cr_sp':('Sekido: impacto elétrico','sekido','bolt',5,5,9,34,25,0,'slam rise'),
'cr_sk':('Karaku: corrente de ar','karaku','wind',6,5,10,29,25,0,'low palm'),
'cr_ult':('Aizetsu: erupção rubra','aizetsu','burst',12,4,13,23,50,0,'focus slam'),
'air_lp':('Urogi: garra aérea','urogi','flash',1,5,4,54,0,0,'jab'),
'air_lk':('Urogi: giro de asas','urogi','arc',1,5,5,61,0,0,'spin'),
'air_hv':('Urogi: rajada alada','urogi','sonic',4,4,7,35,0,0,'open palm'),
'air_sp':('Urogi: eco dourado','urogi','sonic',5,5,8,34,25,0,'focus open'),
'air_sk':('Karaku: ciclone celeste','karaku','wind',7,4,10,26,25,0,'open cross'),
'air_ult':('Urogi: tempestade sonora','urogi','storm',12,4,13,24,50,0,'open focus'),
'air_d_lp':('Urogi: mergulho','urogi','dash',1,5,5,54,0,0,'dash'),
'air_d_lk':('Aizetsu: arco descendente','aizetsu','arc',2,5,6,39,0,0,'low cross'),
'air_d_hv':('Sekido: clarão descendente','sekido','bolt',3,5,8,42,0,0,'slam'),
'air_d_sp':('Aizetsu: onda descendente','aizetsu','wave',5,5,9,35,25,0,'slam palm'),
'air_d_sk':('Karaku: funil de vento','karaku','storm',8,4,10,26,25,0,'open palm'),
'air_d_ult':('Sekido: queda de trovões','sekido','pillars',12,5,12,23,50,0,'slam rise'),
 'throw':('Troca de emoção','aizetsu','flash',1,5,5,90,0,0,'cross'),
'sp_ult':('Quatro emoções: tempestade conjunta','sekido','team',24,4,17,14,75,0,'focus rise cross open'),
'sk_ult':('Karaku e Urogi: tempestade dupla','karaku','duo',18,4,15,18,75,0,'open palm cross'),
'hv_ult':('Sekido e Aizetsu: clarão duplo','sekido','duo2',20,4,15,16,75,0,'rise cross slam'),
'air_sp_ult':('Quatro emoções celestes','urogi','team',20,4,12,16,75,0,'open cross rise'),
'air_sk_ult':('Tempestade dupla celeste','karaku','duo',16,4,12,19,75,0,'open palm'),
'air_hv_ult':('Clarão duplo celeste','sekido','duo2',16,4,12,19,75,0,'rise cross'),
}
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBO_SPECS={}
for btn,forms,keys in [('lp',FORMS,('jab','cross','palm','open')),('lk',('aizetsu','karaku','sekido'),('low','cross','rise'))]:
 for i,(form,key) in enumerate(zip(forms,keys),1):
  COMBO_SPECS[f'combo_{btn}_{i}']=(f'{form.title()}: encadeamento {i}',form,'flash' if form=='sekido' else 'arc' if form=='aizetsu' else 'wind' if form=='karaku' else 'sonic',1,5,4,0,0,0,key)
def spec(slot):return DATA.get(ALIASES.get(slot,slot)) or COMBO_SPECS.get(slot)
def form_pose(form):
 return dict(GUARD,lean={'sekido':0,'aizetsu':9,'karaku':-5,'urogi':14}[form],arm_f={'sekido':(35,145),'aizetsu':(65,93),'karaku':(35,160),'urogi':(60,110)}[form],arm_b=(-25,88),leg_f=(30,-6),leg_b=(-29,-8),ht_form=form)
def animation(slot,u,m):
 cfg=spec(slot);u=max(0,min(1,u));air=slot.startswith('air_') or slot=='d_air_hv'
 if not cfg:return dict(form_pose('sekido'),ground=not air,ht_fx='flash',ht_power=0,ht_phase=0,ht_u=u)
 name,form,style,hits,gap,start,damage,cost,adv,seq=cfg
 q=max(0,min(.999999,(u-1/3)*3));idx=min(hits-1,int(q*max(1,m.active)/gap));f=q*max(1,m.active)/gap
 if style in ('team','duo','duo2'):
  forms=FORMS if style=='team' else ('karaku','urogi') if style=='duo' else ('sekido','aizetsu');form=forms[min(len(forms)-1,idx*len(forms)//hits)]
 keys=seq.split();base=form_pose(form);base={k:base[k] for k in GUARD};prep=dict(base,arm_f=(17,151),lean=-8);target=POSE[keys[idx%len(keys)]];frac=f%1 if hits>1 else q
 if u<1/3:p=mix(base,prep,u*3);power=max(0,(u*3-.65)*1.3)
 elif u<2/3:p=mix(target,prep,frac*2) if frac<.5 else mix(prep,target,(frac-.5)*2);power=.55+.45*(1-frac)
 else:p=mix(target,base,(u-2/3)*3);power=max(0,.55*(1-(u-2/3)*6))
 if air:p['leg_f']=(p['leg_f'][0]+12,p['leg_f'][1]-20);p['leg_b']=(p['leg_b'][0]-10,p['leg_b'][1]-24)
 if slot.startswith('cr_'):p['leg_f']=(max(48,p['leg_f'][0]),min(-20,p['leg_f'][1]));p['leg_b']=(min(-40,p['leg_b'][0]),p['leg_b'][1])
 return dict(p,ground=not air,ht_form=form,ht_fx=style,ht_power=power,ht_phase=f,ht_u=u)
def build():
 moves={};poses={}
 for slot,(name,form,style,hits,gap,start,damage,cost,adv,seq) in DATA.items():
  air=slot.startswith('air_');low=slot in ('cr_lp','cr_lk');reach=245 if cost else 145 if hits>1 else 92
  moves[slot]=AttackData(name,start,(hits-1)*gap+1 if hits>1 else 5,20 if cost>=50 else 12,damage=damage,hitbox=(-12,48 if low else 110,reach,48 if low else 110),level='low' if low else 'overhead' if air else 'mid',hitstun=24,blockstun=14,knockback=220 if cost else 140,block_knockback=8 if hits>1 else 55,hitstop=1 if hits>1 else 5,rehit=gap if hits>1 else 0,move_vx=adv,move_window=(0,start) if adv else None,launch=(160,150) if cost else None,knockdown=bool(cost),hover_air=air,cost=cost,spark='heavy' if cost else 'medium',shake=.4 if cost>=50 else .12,scaling_floor=.52,cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else ())
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src])
 for slot,m in moves.items():poses[slot]=[animation(slot,u,m) for u in (0,.35,.65,1)]
 poses['idle']=[dict(form_pose('sekido'),hip=(0,i*.5)) for i in (0,1,0,-1)]
 poses['intro']=[form_pose(f) for f in ('urogi','karaku','aizetsu','sekido')]
 poses['win']=[form_pose(f) for f in ('sekido','aizetsu','karaku','urogi','sekido')]
 rig=dict(hantengu_sprite=True,scale=1.18,canvas_w=310,skin=(176,115,83),hair=(43,35,47),hair_style='madara',eye=(245,74,82),torso=(50,39,52),under=(50,39,52),belt=(88,57,140),arm_up=(50,39,52),arm_lo=(50,39,52),leg_up=(49,39,50),leg_lo=(49,39,50),boot=(48,37,45),aura=(115,183,255),tz_style_finish=False)
 return CharacterData('hantengu','Hantengu','Demon Slayer','Quatro Emoções',accent=(115,183,255),max_health=3690,walk_speed=182,dash_speed=620,jump_velocity=520,stand_h=94,crouch_h=62,moves=moves,poses=poses,rig=rig)
