"""Regression of scene transitions, without graphical dependencies.
Execute actual menu/scene methods with lightweight stand-ins for rendering and game objects.
"""
import ast
from pathlib import Path
from types import SimpleNamespace as NS
import unittest

ROOT=Path(__file__).resolve().parents[1]

class Scene:
    def __init__(self, game): self.game=game; self.t=0
    def update(self, dt): self.t+=dt

class Game:
    def __init__(self): self.sprites=NS(clips=lambda d: {}); self.gamepads=NS(clear=lambda:None,consume=lambda i:None,rumble=lambda *a:None)
    def set_scene(self, scene): self.scene=scene

def selection(game,mode,cpu_difficulty='normal'):
    return NS(mode=mode,cpu_difficulty=cpu_difficulty)

def fight(game,id1,id2,stage_id,mode,cpu_difficulty='normal'):
    return NS(ids=(id1,id2),stage_id=stage_id,mode=mode,cpu_difficulty=cpu_difficulty)

def extract(filename, cls, methods, env):
    tree=ast.parse((ROOT/filename).read_text(encoding='utf-8'))
    node=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name==cls)
    node.body=[n for n in node.body if isinstance(n,ast.FunctionDef) and n.name in methods]
    exec(compile(ast.Module(body=[node],type_ignores=[]),filename,'exec'),env)
    return env[cls]

class ModeTransitions(unittest.TestCase):
    def test_result_and_pause_all_modes(self):
        env=dict(Scene=Scene, CharSelectScene=selection, FightScene=fight, MainMenuScene=lambda g:None, user={'show_hitboxes':False})
        extract('menus.py','MenuList',{'__init__','handle','move'},env)
        Result=extract('scenes.py','ResultScene',{'__init__','_rematch'},env)
        # keep the real fight class separately so the result menu still uses stand-in constructor
        env2=dict(env); F=extract('scenes.py','FightScene',{'_build_menu','_restart','_resume','_toggle_hb'},env2); env2['FightScene']=fight
        for mode in ('versus','cpu','cpu_vs_cpu','training'):
            for diff in ('facil','normal','dificil'):
                with self.subTest(mode=mode,difficulty=diff):
                    game=Game(); match=NS(mode=mode,winner=0,wins=[2,0],fighters=[NS(stats={},data=NS())]*2,stage=NS(),training_cfg={})
                    r=Result(game,match,('minato','jotaro'),'stage',diff)
                    r.menu.handle('confirm'); self.assertEqual((game.scene.mode,game.scene.cpu_difficulty,game.scene.ids,game.scene.stage_id),(mode,diff,('minato','jotaro'),'stage'))
                    r.menu.move(1); r.menu.handle('confirm'); self.assertEqual((game.scene.mode,game.scene.cpu_difficulty),(mode,diff))
                    f=F(game); f.mode=mode; f.cpu_difficulty=diff; f.ids=('minato','jotaro'); f.stage_id='stage'; f.training=mode=='training'; f.match=match
                    item=next(i for i in f._build_menu().items if i['label']=='Seleção de personagens'); item['action'](); self.assertEqual((game.scene.mode,game.scene.cpu_difficulty),(mode,diff))
                    f._restart(); self.assertEqual((game.scene.mode,game.scene.cpu_difficulty),(mode,diff))
    def test_fight_passes_difficulty_to_result(self):
        env=dict(Scene=Scene, SIM_DT=1/60, MAX_FRAME_TIME=.1, MATCH_END_FRAMES=115, merge=lambda a,b:None, ResultScene=lambda game,m,ids,stage,diff:NS(mode=m.mode,cpu_difficulty=diff))
        F=extract('scenes.py','FightScene',{'update'},env)
        for mode in ('versus','cpu','cpu_vs_cpu'):
            game=Game(); f=F(game); f.mode=mode; f.cpu_difficulty='dificil'; f.ids=('minato','jotaro'); f.stage_id='stage'; f.paused=False; f.training=False; f.acc=0
            f.pad=[NS(consume=lambda:None)]*2; f.ai_p1=f.ai_p2=NS(controls=lambda *a:None)
            f.match=NS(mode=mode,fighters=[NS(stats={'hits':0,'damage':0})]*2,step=lambda *a:None,over=True,phase_t=116)
            f.hud=NS(update=lambda m:None); f.update(1/60)
            self.assertEqual((game.scene.mode,game.scene.cpu_difficulty),(mode,'dificil'))

if __name__=='__main__': unittest.main(verbosity=2)
