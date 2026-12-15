"""Regression for the effective FightScene.draw, including both Muzan forms."""
import ast
from pathlib import Path
from types import SimpleNamespace
import unittest
from characters import load_character

class FighterRenderDispatchTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[1]
        tree = ast.parse((root / 'scenes.py').read_text(encoding='utf-8'))
        cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'FightScene')
        draws = [n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == 'draw']
        self.assertEqual(len(draws), 1, 'Duplicate draw overrides character effects')
        draw = draws[-1]
        self.dispatch = next(n for n in ast.walk(draw) if isinstance(n, ast.If) and any(isinstance(x, ast.Call) and isinstance(x.func, ast.Name) and x.func.id == 'muzan_layer' for x in ast.walk(n.test)))
        self.imports = {a.asname or a.name: n.module for n in ast.walk(draw) if isinstance(n, ast.ImportFrom) for a in n.names if a.name == 'fighter_layer'}
        self.assertEqual(self.imports['muzan_layer'], 'renders.muzan_render')
        self.assertEqual(self.imports['josuke_layer'], 'renders.josuke_render')
        self.assertEqual(self.imports['giorno_layer'], 'renders.giorno_render')
        self.assertEqual(self.imports['jolyne_layer'], 'renders.jolyne_render')

    def test_render_dispatch(self):
        cases = [('muzan', 0), ('muzan', 1), ('josuke', 0), ('giorno', 0), ('giorno', 1), ('jolyne', 0), ('goku', 0)]
        for cid, form in cases:
            with self.subTest(cid=cid, form=form):
                data = load_character(cid, form=form) if cid in ('muzan','giorno') else load_character(cid)
                handled = []
                def layer(name):
                    def run(w, f, frame, cam, gy):
                        if name == cid:
                            handled.append((name, f.data.rig.get(name+'_form', 0)))
                            return True
                        return False
                    return run
                env = {name: layer(mod.rsplit('.', 1)[-1].removesuffix('_render')) for name, mod in self.imports.items()}
                env.update(w=SimpleNamespace(blit=lambda *args: handled.append(('fallback',0))), f=SimpleNamespace(data=data), frame=None, cam=0, GY=0, blit_x=0, blit_y=0)
                exec(compile(ast.Module(body=[self.dispatch], type_ignores=[]), '<FightScene.draw>', 'exec'), env)
                self.assertEqual(handled, [('fallback',0)] if cid == 'goku' else [(cid, form)])
