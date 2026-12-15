"""Regression for VS labels and transition (no graphical dependencies)."""
import ast
from pathlib import Path
from types import SimpleNamespace as NS
import unittest
from characters import load_character

class Scene:
    def __init__(self, game): self.game = game
    def update(self, dt): pass

class Surface:
    def __init__(self, *args): pass
    def fill(self, *args): pass
    def blit(self, *args): pass

class VSRegression(unittest.TestCase):
    def test_labels_and_loading(self):
        labels=[]
        chars={i:load_character(i) for i in ('minato','jotaro','shinobu','rengoku')}
        stage=NS(name='Terra Rochosa', thumbnail=lambda size: None)
        pygame=NS(draw=NS(rect=lambda *a,**k:None), Surface=Surface, SRCALPHA=1)
        env=dict(Scene=Scene, pygame=pygame, ui=NS(text=lambda surf,s,*a,**k:labels.append(s)),
                 INTERNAL_W=640, INTERNAL_H=360, load_character=chars.__getitem__,
                 load_stage=lambda sid:stage, FightScene=lambda game,*a,**k:NS(args=a,preload=k['preload']))
        root=Path(__file__).resolve().parents[1]
        tree=ast.parse((root/'scenes.py').read_text(encoding='utf-8'))
        cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='VSScene')
        exec(compile(ast.Module(body=[cls],type_ignores=[]),'scenes.py','exec'),env)
        for ids in [('minato','jotaro'),('shinobu','rengoku')]:
            for mode in ('versus','cpu','cpu_vs_cpu','training'):
                with self.subTest(ids=ids,mode=mode):
                    labels.clear()
                    game=NS(sprites=NS(portrait=lambda d:None,clips=lambda d:{'id':d.id}))
                    game.set_scene=lambda s:setattr(game,'scene',s)
                    vs=env['VSScene'](game,*ids,'rocky',mode,'dificil')
                    game.scene=vs
                    vs._draw_bg=lambda surf:None
                    vs._draw_portrait=lambda *a:None
                    for _ in range(100):
                        if game.scene is not vs: break
                        vs.update(1/60)
                        if game.scene is vs: vs.draw(Surface())
                    self.assertIsNot(game.scene,vs)
                    for i in ids:
                        self.assertIn(chars[i].anime, labels)
                        self.assertIn(chars[i].name.upper(),labels)
                    self.assertEqual(game.scene.args,(*ids,'rocky',mode,'dificil'))
                    self.assertEqual(game.scene.preload['clips'],[{'id':i} for i in ids])
                    self.assertEqual(vs.fade_alpha,255)

if __name__=='__main__': unittest.main()
