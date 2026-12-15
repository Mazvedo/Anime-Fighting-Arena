import math
"""Banco de sprites: cria clips por personagem e permite sobrescrever
animações com spritesheets externos (assets/characters/<id>/)."""
import json
import os

import pygame

import sprites

ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "characters")


def load_external(char_id, names=None):
    """Lê assets/characters/<id>/animations.json (formato em assets/README.md)."""
    folder = os.path.join(ASSET_DIR, char_id)
    cfg = os.path.join(folder, "animations.json")
    if not os.path.isfile(cfg):
        return {}
    try:
        with open(cfg, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        sheet = pygame.image.load(os.path.join(folder, data["sheet"])).convert_alpha()
        clips = {}
        for name, a in data["animations"].items():
            if names is not None and name not in names:
                continue
            ox, oy = a.get("origin", [sprites.CX, sprites.GY])
            frames = []
            for (x, y, w, h) in a["frames"]:
                canvas = pygame.Surface((sprites.CW, sprites.CH), pygame.SRCALPHA)
                canvas.blit(sheet, (sprites.CX - ox, sprites.GY - oy), pygame.Rect(x, y, w, h))
                frames.append(canvas)
            clips[name] = sprites.Clip(frames, a.get("mode", "loop"), a.get("fps", 8))
        return clips
    except (OSError, ValueError, KeyError, pygame.error):
        return {}


class SpriteBank:
    def __init__(self):
        self._clips = {}
        self._portraits = {}
        self._menu_previews = {}

    def clips(self, data):
        key = (data.id, data.rig.get(data.id+"_form",0)) if data.id in ("muzan","giorno","kakuzu","deku") else data.id
        if key not in self._clips:
            clips = sprites.build_clips(data, attack_frames=1) if data.id in ("muzan","josuke","giorno","jolyne","johnny","gappy","jonathan","kira","diavolo","naruto_kid","naruto_one_tail","sasuke_cs2","sakura","tobirama","hiruzen","tsunade","shikamaru","itachi","hidan","kakuzu","kisame","sasori","konan","orochimaru","shisui","sasuke","ichigo","ichigo_tybw","byakuya","grimmjow","yoruichi","urahara","orihime","yhwach","renji") else sprites.build_clips(data)
            clips.update(load_external(data.id))
            self._clips[key] = clips
        return self._clips[key]

    def portrait(self, data):
        if data.id not in self._portraits:
            self._portraits[data.id] = sprites.render_portrait(data)
        return self._portraits[data.id]


    def menu_preview(self, data, ticks, locked, flip, width, height):
        """Render only one idle/win frame per call until the small clip is ready.

        Never builds attack clips here. Only panel-sized surfaces are retained,
        and bounding boxes, scaling and flips are reused on subsequent draws.
        """
        name = "win" if locked else "idle"
        key = (data.id, name, width, height)
        if key not in self._menu_previews:
            external = load_external(data.id, names={name}).get(name)
            poses = (sprites._win_poses() if locked else sprites.character_idle_poses(data)) if external is None else None
            self._menu_previews[key] = dict(poses=poses, external=external, frames=[],
                                           fps=external.fps if external is not None else (6 if locked else 12),
                                           mode=external.mode if external is not None else "loop")
        cache = self._menu_previews[key]
        external, poses, frames = cache["external"], cache["poses"], cache["frames"]
        count = len(external.frames) if external is not None else len(poses)
        if not count:
            return None
        if len(frames) < count:
            i = len(frames)
            if external is not None:
                frame = external.frames[i]
            else:
                cw = sprites.clip_canvas_width(data.rig)
                frame = sprites.render_pose(data.rig, poses[i], canvas=(cw, sprites.CH), anchor=(cw // 2, sprites.GY))
            bb = frame.get_bounding_rect(min_alpha=17)
            if bb.w and bb.h:
                target = 88.0 if data.id in ("gon", "killua") else (126.0 if data.id == "broly" else 106.0)
                sc = min(target / bb.h, (width - 16) / bb.w, (height - 58) / bb.h)
                size = (max(1, round(bb.w * sc)), max(1, round(bb.h * sc)))
                image = pygame.transform.scale(frame.subsurface(bb), size)
                frames.append((image, pygame.transform.flip(image, True, False)))
            else:
                image = pygame.Surface((1, 1), pygame.SRCALPHA)
                frames.append((image, image))
        index = int(ticks * cache["fps"] / 60.0) % len(frames) if cache["mode"] == "loop" else 0
        return frames[index][bool(flip)]


def fighter_frame(clips, fighter, bank=None):
    if fighter.data.rig.get("luffy_pts"):
        from luffy_pts_evolution import fighter_frame as pts_frame
        return pts_frame(fighter)
    # All neutral chains share the continuous pose clock, including native rigs.
    if fighter.data.rig.get('luffy_base_rework') and (getattr(fighter,'ki_charging',False) or (fighter.state=='attack' and fighter.move)):
        from characters.luffy_base_rework import pose_at
        rig=fighter.data.rig;cw=sprites.clip_canvas_width(rig)
        if getattr(fighter,'ki_charging',False):
            ph=fighter.state_t*.18
            p=dict(lean=3,arm_f=(142,170),arm_b=(-142,-170),leg_f=(30,-12),leg_b=(-30,12),hip=(0,math.sin(ph)*.6))
        else:
            target=getattr(fighter,'lf_target',None)
            p=pose_at(fighter.data,fighter.move,fighter.move_f,getattr(fighter,'_combo_entry_pose',None),abs(target.x-fighter.x) if target is not None else None)
        fr=sprites.render_pose(rig,sprites.full(p),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.state == 'attack' and fighter.move and getattr(fighter.move,'flow_v2',False):
        from combo_flow import frame
        return frame(fighter)
    if fighter.data.rig.get("zeus_sprite"):
        from zeus_evolution import fighter_frame as zeus_frame
        return zeus_frame(fighter)
    if fighter.data.rig.get("deku_new_sprite"):
        from deku_evolution import fighter_frame as deku_frame
        return deku_frame(fighter)
    if fighter.data.id == "kaneki":
        from kaneki_evolution import fighter_frame as kaneki_frame
        return kaneki_frame(fighter)
    if fighter.data.id == 'mirio' and fighter.state == 'attack' and fighter.move:
        from characters.mirio import pose_at
        from player import phase_u
        m=fighter.move;t=max(0,fighter.move_f)
        u=(t/max(1,m.startup)/3 if t<m.startup else 1/3+2/3*min(1,(t-m.startup)/max(1,m.total-m.startup))) if m.projectile else phase_u(m,t)
        cw=sprites.clip_canvas_width(fighter.data.rig)
        fr=sprites.render_pose(fighter.data.rig,pose_at(m.slot,u,m),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'kirishima' and fighter.state == 'attack' and fighter.move:
        from characters.kirishima import pose_at
        from player import phase_u
        m=fighter.move;t=max(0,fighter.move_f)
        u=(t/max(1,m.startup)/3 if t<m.startup else 1/3+2/3*min(1,(t-m.startup)/max(1,m.total-m.startup))) if m.projectile else phase_u(m,t)
        cw=sprites.clip_canvas_width(fighter.data.rig)
        fr=sprites.render_pose(fighter.data.rig,pose_at(m.slot,u,m),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'power' and fighter.state == 'attack' and fighter.move:
        from characters.power import pose_at
        from player import phase_u
        m=fighter.move;t=max(0,fighter.move_f)
        u=(t/max(1,m.startup)/3 if t<m.startup else 1/3+2/3*min(1,(t-m.startup)/max(1,m.total-m.startup))) if m.projectile else phase_u(m,t)
        cw=sprites.clip_canvas_width(fighter.data.rig)
        fr=sprites.render_pose(fighter.data.rig,pose_at(m.slot,u,m),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'matsumoto' and fighter.state == 'attack' and fighter.move:
        from characters.matsumoto import pose_at
        from player import phase_u
        m=fighter.move;t=max(0,fighter.move_f)
        u=(t/max(1,m.startup)/3 if t<m.startup else 1/3+2/3*min(1,(t-m.startup)/max(1,m.total-m.startup))) if m.projectile else phase_u(m,t)
        cw=sprites.clip_canvas_width(fighter.data.rig)
        fr=sprites.render_pose(fighter.data.rig,pose_at(m.slot,u,m),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'shanks' and fighter.state == 'attack' and fighter.move:
        from characters.shanks import pose_at
        from player import phase_u
        m=fighter.move;t=max(0,fighter.move_f)
        u=(t/max(1,m.startup)/3 if t<m.startup else 1/3+2/3*min(1,(t-m.startup)/max(1,m.total-m.startup))) if m.projectile else phase_u(m,t)
        cw=sprites.clip_canvas_width(fighter.data.rig)
        fr=sprites.render_pose(fighter.data.rig,pose_at(m.slot,u,m),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'gol_d_roger' and fighter.state == 'attack' and fighter.move:
        from characters.gol_d_roger import pose_at
        from player import phase_u
        m=fighter.move;t=max(0,fighter.move_f)
        u=(t/max(1,m.startup)/3 if t<m.startup else 1/3+2/3*min(1,(t-m.startup)/max(1,m.total-m.startup))) if m.projectile else phase_u(m,t)
        cw=sprites.clip_canvas_width(fighter.data.rig)
        fr=sprites.render_pose(fighter.data.rig,pose_at(m.slot,u,m),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'qin_shi_huang' and fighter.state == 'attack' and fighter.move:
        from characters.qin_shi_huang import pose_at
        from player import phase_u
        m=fighter.move;t=max(0,fighter.move_f)
        u=(t/max(1,m.startup)/3 if t<m.startup else 1/3+2/3*min(1,(t-m.startup)/max(1,m.total-m.startup))) if m.projectile else phase_u(m,t)
        cw=sprites.clip_canvas_width(fighter.data.rig)
        fr=sprites.render_pose(fighter.data.rig,pose_at(m.slot,u,m),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'nikola_tesla' and fighter.state == 'attack' and fighter.move:
        from characters.nikola_tesla import pose_at
        from player import phase_u
        m=fighter.move;t=max(0,fighter.move_f)
        u=(t/max(1,m.startup)/3 if t<m.startup else 1/3+2/3*min(1,(t-m.startup)/max(1,m.total-m.startup))) if m.projectile else phase_u(m,t)
        cw=sprites.clip_canvas_width(fighter.data.rig)
        fr=sprites.render_pose(fighter.data.rig,pose_at(m.slot,u,m),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'kizaru' and fighter.state == 'attack' and fighter.move:
        from characters.kizaru import pose_at
        from player import phase_u
        m=fighter.move;t=max(0,fighter.move_f)
        u=(t/max(1,m.startup)/3 if t<m.startup else 1/3+2/3*min(1,(t-m.startup)/max(1,m.total-m.startup))) if m.projectile else phase_u(m,t)
        cw=sprites.clip_canvas_width(fighter.data.rig)
        fr=sprites.render_pose(fighter.data.rig,pose_at(m.slot,u,m),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'jogo' and fighter.state == 'attack' and fighter.move:
        from characters.jogo import pose_at
        from player import phase_u
        m=fighter.move;t=max(0,fighter.move_f)
        u=(t/max(1,m.startup)/3 if t<m.startup else 1/3+2/3*min(1,(t-m.startup)/max(1,m.total-m.startup))) if m.projectile else phase_u(m,t)
        cw=sprites.clip_canvas_width(fighter.data.rig)
        fr=sprites.render_pose(fighter.data.rig,pose_at(m.slot,u,m),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'endeavor' and fighter.state == 'attack' and fighter.move:
        from characters.endeavor import pose_at
        from player import phase_u
        m=fighter.move;t=max(0,fighter.move_f)
        u=(t/max(1,m.startup)/3 if t<m.startup else 1/3+2/3*min(1,(t-m.startup)/max(1,m.total-m.startup))) if m.projectile else phase_u(m,t)
        cw=sprites.clip_canvas_width(fighter.data.rig)
        fr=sprites.render_pose(fighter.data.rig,pose_at(m.slot,u,m),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'dabi' and fighter.state == 'attack' and fighter.move:
        from characters.dabi import pose_at
        from player import phase_u
        m=fighter.move;t=max(0,fighter.move_f)
        u=(t/max(1,m.startup)/3 if t<m.startup else 1/3+2/3*min(1,(t-m.startup)/max(1,m.total-m.startup))) if m.projectile else phase_u(m,t)
        cw=sprites.clip_canvas_width(fighter.data.rig)
        fr=sprites.render_pose(fighter.data.rig,pose_at(m.slot,u,m),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'all_might' and fighter.state == 'attack' and fighter.move:
        from characters.all_might import pose_at
        from player import phase_u
        m=fighter.move;t=max(0,fighter.move_f)
        u=(t/max(1,m.startup)/3 if t<m.startup else 1/3+2/3*min(1,(t-m.startup)/max(1,m.total-m.startup))) if m.projectile else phase_u(m,t)
        cw=sprites.clip_canvas_width(fighter.data.rig)
        fr=sprites.render_pose(fighter.data.rig,pose_at(m.slot,u,m),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'bakugo' and fighter.state == 'attack' and fighter.move:
        from characters.bakugo import pose_at
        from player import phase_u
        m=fighter.move;t=max(0,fighter.move_f)
        u=(t/max(1,m.startup)/3 if t<m.startup else 1/3+2/3*min(1,(t-m.startup)/max(1,m.total-m.startup))) if m.projectile else phase_u(m,t)
        cw=sprites.clip_canvas_width(fighter.data.rig)
        fr=sprites.render_pose(fighter.data.rig,pose_at(m.slot,u,m),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'david_martinez' and fighter.state == 'attack' and fighter.move:
        from characters.david_martinez import pose_at
        from player import phase_u
        m=fighter.move;t=max(0,fighter.move_f)
        u=phase_u(m,t)
        cw=sprites.clip_canvas_width(fighter.data.rig)
        fr=sprites.render_pose(fighter.data.rig,pose_at(m.slot,u,m),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr

    if fighter.data.id == 'hinata_shoyo' and fighter.state == 'attack' and fighter.move:
        from characters.hinata_shoyo import pose_at
        from player import phase_u
        m=fighter.move;t=max(0,fighter.move_f)
        u=(t/max(1,m.startup)/3 if t<m.startup else 1/3+2/3*min(1,(t-m.startup)/max(1,m.total-m.startup))) if m.projectile else phase_u(m,t)
        cw=sprites.clip_canvas_width(fighter.data.rig)
        fr=sprites.render_pose(fighter.data.rig,pose_at(m.slot,u,m),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.rig.get("six_paths"):
        from six_paths_evolution import fighter_frame as six_frame
        return six_frame(fighter)
    if fighter.data.rig.get("escanor_sprite"):
        from escanor_evolution import fighter_frame as esc_frame
        return esc_frame(fighter)
    if fighter.data.rig.get("meliodas_sprite"):
        from meliodas_evolution import fighter_frame as mel_frame
        return mel_frame(fighter)
    if fighter.data.id == "eren":
        from eren_evolution import fighter_frame as eren_frame
        return eren_frame(fighter)
    if fighter.data.id == "hitsugaya" and (fighter.state == "hitsugaya_transform" or fighter.data.rig.get("hitsugaya_stage",0)):
        from hitsugaya_evolution import fighter_frame as evolution_frame
        return evolution_frame(fighter)
    if fighter.data.id == 'rukia' and fighter.state == 'attack' and fighter.move:
        from renders.rukia_ice import frame,kind
        if kind(fighter.move.projectile) in ('bankai_togame','absolute_zero'):
            fr=frame(fighter.data,fighter.move.slot,fighter.move_f)
            return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id in ("muzan","giorno") and fighter.data.rig.get(fighter.data.id+"_form",0) and bank is not None:
        clips = bank.clips(fighter.data)
    if fighter.data.id == "kisame" and fighter.state == "attack" and fighter.move and fighter.move.slot in fighter.data.moves:
        from renders.kisame_render import frame
        from player import phase_u
        fr=frame(fighter.data,fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == "sasori" and fighter.state == "attack" and fighter.move and fighter.move.slot in fighter.data.moves:
        from renders.sasori_render import frame
        from player import phase_u
        fr=frame(fighter.data,fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == "konan" and fighter.state == "attack" and fighter.move and fighter.move.slot in fighter.data.moves:
        from renders.konan_render import frame
        from player import phase_u
        fr=frame(fighter.data,fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id=="renji" and fighter.state in ("dash","backdash"):
        from renders.renji_render import dash_frame
        fr=dash_frame(fighter.data,fighter.state_t,fighter.state=="backdash")
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id=="renji" and fighter.state=="attack" and fighter.move and fighter.move.slot in fighter.data.moves:
        from renders.renji_render import frame
        from player import phase_u
        fr=frame(fighter.data,fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id=="yhwach" and fighter.state in ("dash","backdash"):
        from renders.yhwach_render import dash_frame
        fr=dash_frame(fighter.data,fighter.state_t,fighter.state=="backdash")
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id=="yhwach" and fighter.state=="attack" and fighter.move and fighter.move.slot in fighter.data.moves:
        from renders.yhwach_render import frame
        from player import phase_u
        fr=frame(fighter.data,fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id=="orihime" and fighter.state in ("dash","backdash"):
        from renders.orihime_render import dash_frame
        fr=dash_frame(fighter.data,fighter.state_t,fighter.state=="backdash")
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id=="orihime" and fighter.state=="attack" and fighter.move and fighter.move.slot in fighter.data.moves:
        from renders.orihime_render import frame
        from player import phase_u
        fr=frame(fighter.data,fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id=="urahara" and fighter.state in ("dash","backdash"):
        from renders.urahara_render import dash_frame
        fr=dash_frame(fighter.data,fighter.state_t,fighter.state=="backdash")
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id=="urahara" and fighter.state=="attack" and fighter.move and fighter.move.slot in fighter.data.moves:
        from renders.urahara_render import frame
        from player import phase_u
        fr=frame(fighter.data,fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id=="yoruichi" and fighter.state in ("dash","backdash"):
        from renders.yoruichi_render import dash_frame
        fr=dash_frame(fighter.data,fighter.state_t,fighter.state=="backdash")
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id=="yoruichi" and fighter.state=="attack" and fighter.move and fighter.move.slot in fighter.data.moves:
        from renders.yoruichi_render import frame
        from player import phase_u
        fr=frame(fighter.data,fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id=="grimmjow" and fighter.state=="attack" and fighter.move and fighter.move.slot in fighter.data.moves:
        from renders.grimmjow_render import frame
        from player import phase_u
        fr=frame(fighter.data,fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id=="byakuya" and fighter.state=="attack" and fighter.move and fighter.move.slot in fighter.data.moves:
        from renders.byakuya_render import frame
        from player import phase_u
        fr=frame(fighter.data,fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.rig.get("ichigo_rework") and fighter.state == "attack" and fighter.move and fighter.move.slot in fighter.data.moves:
        if fighter.data.id == "ichigo_tybw":
            from renders.ichigo_tybw_video import frame
        else:
            from renders.ichigo_rework_render import frame
        from player import phase_u
        fr=frame(fighter.data,fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == "sasuke" and fighter.state == "attack" and fighter.move and fighter.move.slot in fighter.data.moves:
        from renders.ninja_rework_render import frame
        from player import phase_u
        fr=frame(fighter.data,fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == "shisui" and fighter.state in ("dash", "backdash"):
        from renders.shisui_render import dash_frame
        fr=dash_frame(fighter.data, fighter.state_t, back=(fighter.state=="backdash"))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == "shisui" and fighter.state == "attack" and fighter.move and fighter.move.slot in fighter.data.moves:
        from renders.shisui_render import frame
        from characters.shisui import style
        from player import phase_u
        u=phase_u(fighter.move,max(0,fighter.move_f))
        if style(fighter.move.slot)=="cinema": u=fighter.move_f/max(1,fighter.move.total)
        fr=frame(fighter.data,fighter.move.slot,u)
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == "orochimaru" and fighter.state == "attack" and fighter.move and fighter.move.slot in fighter.data.moves:
        from renders.orochimaru_render import frame
        from player import phase_u
        fr=frame(fighter.data,fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == "kakuzu":
        from characters.kakuzu import final_form,form_data
        from renders.kakuzu_render import frame
        from player import phase_u
        d=form_data(fighter.data) if final_form(fighter) else fighter.data
        if fighter.state=="attack" and fighter.move and fighter.move.slot in d.moves:
            fr=frame(d,fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)))
            return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
        if bank is not None:clips=bank.clips(d)
    name, t, u = fighter.anim_info()
    clip = clips.get(name) or clips["idle"]
    if fighter.data.id == 'sasuke_kid' and fighter.state == 'attack' and fighter.move:
        from renders.sasuke_kid_video import frame
        from player import phase_u
        fr=frame(fighter.data,fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)),running=abs(fighter.vx)>1.0)
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'hiruzen' and fighter.state == 'attack' and fighter.move:
        from renders.hiruzen_render import frame
        from player import phase_u
        fr=frame(fighter.data,fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'tobirama' and fighter.state == 'attack' and fighter.move:
        from renders.tobirama_render import frame
        from player import phase_u
        fr=frame(fighter.data,fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'hidan' and fighter.state == 'attack' and fighter.move:
        from renders.hidan_render import frame
        from player import phase_u
        fr=frame(fighter.data,fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'itachi' and fighter.state == 'attack' and fighter.move:
        from renders.itachi_video_render import frame
        from player import phase_u
        fr=frame(fighter.data,fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'shikamaru' and fighter.state == 'attack' and fighter.move:
        from renders.shikamaru_render import frame
        from player import phase_u
        fr=frame(fighter.data,fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'tsunade' and fighter.state == 'attack' and fighter.move:
        from renders.tsunade_render import frame
        from player import phase_u
        fr=frame(fighter.data,fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'sakura' and fighter.state == 'attack' and fighter.move:
        from renders.sakura_render import frame
        from player import phase_u
        fr=frame(fighter.data,fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'sasuke_cs2' and fighter.state == 'attack' and fighter.move:
        from renders.sasuke_cs2_render import frame
        from player import phase_u
        fr=frame(fighter.data,fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)),running=abs(fighter.vx)>1.0)
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'naruto_kid' and fighter.state == 'attack' and fighter.move:
        from renders.naruto_kid_render import frame
        from player import phase_u
        fr=frame(fighter.data,fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'naruto_one_tail' and fighter.state == 'attack' and fighter.move:
        from renders.naruto_one_tail_render import frame
        from player import phase_u
        fr=frame(fighter.data,fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)),running=abs(fighter.vx)>1.0,orb_offset=getattr(fighter,"n1_orb_offset",56))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'diavolo' and fighter.state == 'attack' and fighter.move:
        from characters.diavolo import animation as da
        from player import phase_u
        rig=fighter.data.rig;cw=sprites.clip_canvas_width(rig)
        pose=sprites.full(da(fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)),fighter.move))
        fr=sprites.render_pose(rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'kira' and fighter.state == 'attack' and fighter.move:
        from characters.kira import animation as ka
        from player import phase_u
        rig=fighter.data.rig; cw=sprites.clip_canvas_width(rig)
        pose=sprites.full(ka(fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)),fighter.move))
        fr=sprites.render_pose(rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'jonathan' and fighter.state == 'attack' and fighter.move:
        from characters.jonathan import animation as ja, TABLE, ALIASES, COMBOS
        from player import phase_u
        slot = fighter.move.slot
        if slot in TABLE or slot in ALIASES or slot in COMBOS:
            rig = fighter.data.rig; cw = sprites.clip_canvas_width(rig)
            pose = sprites.full(ja(slot, phase_u(fighter.move, max(0, fighter.move_f)), fighter.move))
            fr = sprites.render_pose(rig, pose, canvas=(cw,sprites.CH), anchor=(cw//2,sprites.GY))
            return pygame.transform.flip(fr,True,False) if fighter.facing < 0 else fr
    if fighter.data.id == 'johnny' and fighter.state == 'attack' and fighter.move:
        from characters.johnny import animation as ja
        from player import phase_u
        rig=fighter.data.rig;cw=sprites.clip_canvas_width(rig)
        pose=sprites.full(ja(fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)),fighter.move))
        fr=sprites.render_pose(rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id in ('jolyne','gappy') and fighter.state == 'attack' and fighter.move:
        if fighter.data.id == 'gappy':
            from characters.gappy import animation as ja
        else:
            from characters.jolyne import animation as ja
        from player import phase_u
        rig=fighter.data.rig;cw=sprites.clip_canvas_width(rig)
        pose=sprites.full(ja(fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)),fighter.move))
        fr=sprites.render_pose(rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'giorno' and fighter.state == 'attack' and fighter.move:
        from characters.giorno import animation as ga
        from player import phase_u
        rig=fighter.data.rig;cw=sprites.clip_canvas_width(rig)
        u=phase_u(fighter.move,max(0,fighter.move_f)); form=rig.get('giorno_form',0)
        pose=sprites.full(ga(fighter.move.slot,u,fighter.move,form))
        fr=sprites.render_pose(rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        if not form and fighter.move.slot=='hv_ult' and u>=.45:
            weight=max(0.,min(1.,(u-.45)/.23))
            next_frame=sprites.render_pose(dict(rig,giorno_form=1),pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
            fr.set_alpha(round(255*(1-weight)));next_frame.set_alpha(round(255*weight))
            merged=pygame.Surface(fr.get_size(),pygame.SRCALPHA);merged.blit(fr,(0,0));merged.blit(next_frame,(0,0));fr=merged
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'josuke' and fighter.state == 'attack' and fighter.move:
        from characters.josuke import animation as josuke_animation
        from player import phase_u
        rig=fighter.data.rig;cw=sprites.clip_canvas_width(rig)
        pose=sprites.full(josuke_animation(fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)),fighter.move))
        fr=sprites.render_pose(rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if fighter.data.id == 'nezuko'  and fighter.state == 'attack' and fighter.move:
        from characters.nezuko import animation as nez_animation
        from player import phase_u
        rig=fighter.data.rig; cw=sprites.clip_canvas_width(rig)
        pose=sprites.full(nez_animation(fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)),fighter.move))
        fr=sprites.render_pose(rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing < 0 else fr
    if fighter.data.id == 'muzan' and fighter.state == 'attack' and fighter.move:
        from characters.muzan import animation as muzan_animation
        from player import phase_u
        rig=fighter.data.rig; cw=sprites.clip_canvas_width(rig)
        u = phase_u(fighter.move,max(0,fighter.move_f))
        pose=sprites.full(muzan_animation(fighter.move.slot,u,fighter.move,rig.get('muzan_form',0)))
        fr=sprites.render_pose(rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        if not rig.get('muzan_form',0) and fighter.move.slot == 'hv_ult' and u >= .44:
            from characters.muzan import FINAL, mix
            weight=max(0.,min(1.,(u-.44)/.25))
            next_pose=sprites.full(mix(pose, FINAL, max(0.,(u-2/3)*3)))
            next_frame=sprites.render_pose(dict(rig,muzan_form=1),next_pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
            fr.set_alpha(round(255*(1-weight))); next_frame.set_alpha(round(255*weight))
            merged=pygame.Surface(fr.get_size(),pygame.SRCALPHA);merged.blit(fr,(0,0));merged.blit(next_frame,(0,0));fr=merged
        return pygame.transform.flip(fr,True,False) if fighter.facing < 0 else fr
    if fighter.data.id == 'gyutaro'  and fighter.state == 'attack' and fighter.move:
        from characters.gyutaro import animation as gyutaro_animation
        from player import phase_u
        rig=fighter.data.rig; cw=sprites.clip_canvas_width(rig)
        pose=sprites.full(gyutaro_animation(fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)),fighter.move))
        fr=sprites.render_pose(rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing < 0 else fr
    if fighter.data.id == 'gyokko' and fighter.state == 'attack' and fighter.move:
        from characters.gyokko import animation as gyokko_animation
        from player import phase_u
        rig=fighter.data.rig; cw=sprites.clip_canvas_width(rig)
        pose=sprites.full(gyokko_animation(fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)),fighter.move))
        fr=sprites.render_pose(rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing < 0 else fr
    if fighter.data.id == 'hantengu' and fighter.state == 'attack' and fighter.move:
        from characters.hantengu import animation as hantengu_animation
        from player import phase_u
        rig=fighter.data.rig; cw=sprites.clip_canvas_width(rig)
        pose=sprites.full(hantengu_animation(fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)),fighter.move))
        fr=sprites.render_pose(rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing < 0 else fr
    if fighter.data.id == 'akaza' and fighter.state == 'attack' and fighter.move:
        from characters.akaza import animation as akaza_animation
        from player import phase_u
        rig=fighter.data.rig; cw=sprites.clip_canvas_width(rig)
        pose=sprites.full(akaza_animation(fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)),fighter.move))
        fr=sprites.render_pose(rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing < 0 else fr
    if fighter.data.id == 'douma' and fighter.state == 'attack' and fighter.move:
        from characters.douma import animation as ice_animation
        from player import phase_u
        rig=fighter.data.rig; cw=sprites.clip_canvas_width(rig)
        pose=sprites.full(ice_animation(fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)),fighter.move))
        fr=sprites.render_pose(rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing < 0 else fr
    if fighter.data.id == 'kokushibo' and fighter.state == 'attack' and fighter.move:
        from characters.kokushibo import animation as moon_animation
        from player import phase_u
        rig=fighter.data.rig; cw=sprites.clip_canvas_width(rig)
        pose=sprites.full(moon_animation(fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)),fighter.move))
        fr=sprites.render_pose(rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing < 0 else fr
    if fighter.data.id == 'yoriichi' and fighter.state == 'attack' and fighter.move:
        from characters.yoriichi import animation as sun_animation
        from player import phase_u
        rig=fighter.data.rig; cw=sprites.clip_canvas_width(rig)
        pose=sprites.full(sun_animation(fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)),fighter.move))
        fr=sprites.render_pose(rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing < 0 else fr
    if fighter.data.id == 'obanai' and fighter.state == 'attack' and fighter.move:
        from characters.obanai import animation as snake_animation
        from player import phase_u
        rig=fighter.data.rig; cw=sprites.clip_canvas_width(rig)
        pose=sprites.full(snake_animation(fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)),fighter.move))
        fr=sprites.render_pose(rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing < 0 else fr
    if fighter.data.id == 'sanemi' and fighter.state == 'attack' and fighter.move:
        from characters.sanemi import animation as wind_animation
        from player import phase_u
        rig=fighter.data.rig; cw=sprites.clip_canvas_width(rig)
        pose=sprites.full(wind_animation(fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)),fighter.move))
        fr=sprites.render_pose(rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing < 0 else fr
    if fighter.data.id == 'gyomei' and fighter.state == 'attack' and fighter.move:
        from characters.gyomei import animation as stone_animation
        from player import phase_u
        rig=fighter.data.rig; cw=sprites.clip_canvas_width(rig)
        pose=sprites.full(stone_animation(fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)),fighter.move))
        fr=sprites.render_pose(rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing < 0 else fr
    if fighter.data.id == 'mitsuri' and fighter.state == 'attack' and fighter.move:
        from characters.mitsuri import animation as love_animation
        from player import phase_u
        rig=fighter.data.rig; cw=sprites.clip_canvas_width(rig)
        pose=sprites.full(love_animation(fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)),fighter.move))
        fr=sprites.render_pose(rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing < 0 else fr
    if fighter.data.id == 'tokito' and fighter.state == 'attack' and fighter.move:
        from characters.tokito import animation as mist_animation
        from player import phase_u
        rig=fighter.data.rig; cw=sprites.clip_canvas_width(rig)
        pose=sprites.full(mist_animation(fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)),fighter.move))
        fr=sprites.render_pose(rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing < 0 else fr
    if fighter.data.id == 'uzui' and fighter.state == 'attack' and fighter.move:
        from characters.uzui import animation as uz_animation
        from player import phase_u
        rig=fighter.data.rig; cw=sprites.clip_canvas_width(rig)
        pose=sprites.full(uz_animation(fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)),fighter.move))
        fr=sprites.render_pose(rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing < 0 else fr
    if fighter.data.id == 'rengoku' and fighter.state == 'attack' and fighter.move:
        from characters.rengoku import animation as ren_animation
        from player import phase_u
        rig=fighter.data.rig; cw=sprites.clip_canvas_width(rig)
        pose=sprites.full(ren_animation(fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)),fighter.move))
        fr=sprites.render_pose(rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing < 0 else fr
    if fighter.data.id == 'shinobu' and fighter.state == 'attack' and fighter.move:
        from characters.shinobu import animation as shin_animation
        from player import phase_u
        rig=fighter.data.rig; cw=sprites.clip_canvas_width(rig)
        pose=sprites.full(shin_animation(fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)),fighter.move))
        fr=sprites.render_pose(rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing < 0 else fr
    if fighter.data.id == 'tomioka' and fighter.state == 'attack' and fighter.move:
        from characters.tomioka import animation as tomi_animation
        from player import phase_u
        rig=fighter.data.rig; cw=sprites.clip_canvas_width(rig)
        pose=sprites.full(tomi_animation(fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)),fighter.move))
        fr=sprites.render_pose(rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing < 0 else fr
    if fighter.data.id == 'inosuke' and fighter.state == 'attack' and fighter.move:
        from characters.inosuke import animation as ino_animation
        from player import phase_u
        rig=fighter.data.rig; cw=sprites.clip_canvas_width(rig)
        pose=sprites.full(ino_animation(fighter.move.slot,phase_u(fighter.move,max(0,fighter.move_f)),fighter.move))
        fr=sprites.render_pose(rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing < 0 else fr
    if fighter.data.id == 'dio' and name == 'hv_ult' and fighter.move:
        # Use the actual startup clock: jump, leave screen, then the roller
        # projectile draws DIO on top of it until the final impact.
        f = max(0, fighter.move_f)
        cw = fighter.data.rig.get('canvas_w', sprites.CW)
        if 46 <= f < 328:
            return pygame.Surface((cw, sprites.CH), pygame.SRCALPHA)
        if f < 8:
            pose = dict(fighter.data.poses['sp_ult'][3])
        elif f < 46:
            pose = dict(ground=False,lean=-12,arm_f=(145,150),arm_b=(130,150),leg_f=(32,25),leg_b=(-45,-15),dio_hide_stand=True)
        else:
            pose = dict(fighter.data.poses['idle'][0])
        fr = sprites.render_pose(fighter.data.rig, sprites.full(pose), canvas=(cw,sprites.CH), anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing < 0 else fr
    # New normal chains have their own complete rig animation. Do not let
    # legacy projectile/extended-limb renderers replace them with one pose.
    if name.startswith("combo_") and name in fighter.data.poses:
        if name in clips and not (getattr(fighter, "vl_active", False) or getattr(fighter, "mih_evolved", False)):
            return clip.get(t, u, fighter.facing < 0)
        rig = fighter.data.rig
        cw = rig.get("canvas_w", sprites.CW)
        ps = sprites.sample(fighter.data.poses[name], u)
        fr = sprites.render_pose(rig, ps, canvas=(cw, sprites.CH), anchor=(cw//2, sprites.GY))
        from combo_visuals import decorate
        fr = decorate(fr, fighter.data, ps, u)
        return pygame.transform.flip(fr, True, False) if fighter.facing < 0 else fr
    if bank is not None and getattr(fighter.data, "id", "") == "yuji" and fighter.state == "attack" and fighter.move:
        is_crit_state = bool(getattr(fighter.move, "always_crit", False) or getattr(fighter, "crit_hit_active", False))
        if is_crit_state:
            key_c = ("yuji_crit", name, clip.index(t, u), fighter.facing < 0)
            if not hasattr(bank, "_temp_cache"):
                bank._temp_cache = {}
            if key_c not in bank._temp_cache:
                rig_c = dict(fighter.data.rig)
                cw = rig_c.get("canvas_w", sprites.CW)
                if fighter.state == "attack" and fighter.move:
                    keys_p = (fighter.data.poses.get(fighter.move.slot) or fighter.data.poses.get(fighter.move.pose)) or sprites.ATTACKS.get(sprites.pose_key_for(fighter.move)) or sprites.ATTACKS["punch_light"]
                    f_idx = clip.index(t, u)
                    u_frame = f_idx / max(1.0, len(clip.frames) - 1.0)
                    pose_d = dict(sprites.sample(keys_p, u_frame))
                else:
                    pose_d = dict(sprites.full({}))
                pose_d["black_flash_crit"] = True
                pose_d["cursed_fist"] = max(1.25, float(pose_d.get("cursed_fist", 1.0)))
                surf_r = sprites.render_pose(rig_c, pose_d, canvas=(cw, sprites.CH), anchor=(cw // 2, sprites.GY))
                if fighter.facing < 0:
                    surf_r = pygame.transform.flip(surf_r, True, False)
                bank._temp_cache[key_c] = surf_r
            return bank._temp_cache[key_c]
    if bank is not None and fighter.data.id == "minato" and fighter.state == "attack" and fighter.move and getattr(fighter.move, "temp_rig", None):
        tr = fighter.move.temp_rig
        key = (fighter.data.id, fighter.move.slot, clip.index(t, u), fighter.facing < 0)
        if not hasattr(bank, "_temp_cache"):
            bank._temp_cache = {}
        if key not in bank._temp_cache:
            keys_p = (fighter.data.poses.get(fighter.move.slot) or fighter.data.poses.get(fighter.move.pose)) or sprites.ATTACKS.get(sprites.pose_key_for(fighter.move)) or sprites.ATTACKS["punch_light"]
            f_idx = clip.index(t, u)
            u_frame = f_idx / max(1.0, len(clip.frames) - 1.0)
            pose_d = sprites.sample(keys_p, u_frame)
            cw = max(int(fighter.data.rig.get("canvas_w", sprites.CW)), int(tr.get("canvas_w", sprites.CW)))
            base_surf = sprites.render_pose(fighter.data.rig, pose_d, canvas=(cw, sprites.CH), anchor=(cw // 2, sprites.GY))
            temp_surf = sprites.render_pose(tr, pose_d, canvas=(cw, sprites.CH), anchor=(cw // 2, sprites.GY))
            fade_in = min(1.0, max(0.0, u_frame / 0.22))
            fade_out = min(1.0, max(0.0, (1.0 - u_frame) / 0.24))
            temp_alpha = fade_in if u_frame < 0.22 else (fade_out if u_frame > 0.76 else 1.0)
            surf_r = pygame.Surface((cw, sprites.CH), pygame.SRCALPHA)
            surf_r.blit(base_surf, (0, 0))
            if temp_alpha < 0.999:
                temp_surf = temp_surf.copy()
                temp_surf.set_alpha(max(0, min(255, round(255 * temp_alpha))))
            surf_r.blit(temp_surf, (0, 0))
            if fighter.facing < 0:
                surf_r = pygame.transform.flip(surf_r, True, False)
            bank._temp_cache[key] = surf_r
        return bank._temp_cache[key]
    if bank is not None and fighter.state == "attack" and fighter.move and getattr(fighter.move, "temp_rig", None):
        tr = fighter.move.temp_rig
        key = (fighter.data.id, fighter.move.slot, clip.index(t, u), fighter.facing < 0)
        if not hasattr(bank, "_temp_cache"):
            bank._temp_cache = {}
        if key not in bank._temp_cache:
            keys_p = (fighter.data.poses.get(fighter.move.slot) or fighter.data.poses.get(fighter.move.pose)) or sprites.ATTACKS.get(sprites.pose_key_for(fighter.move)) or sprites.ATTACKS["punch_light"]
            f_idx = clip.index(t, u)
            u_frame = f_idx / max(1.0, len(clip.frames) - 1.0)
            pose_d = sprites.sample(keys_p, u_frame)
            cw = tr.get("canvas_w", sprites.CW)
            surf_r = sprites.render_pose(tr, pose_d, canvas=(cw, sprites.CH), anchor=(cw // 2, sprites.GY))
            if fighter.facing < 0:
                surf_r = pygame.transform.flip(surf_r, True, False)
            bank._temp_cache[key] = surf_r
        return bank._temp_cache[key]
    deku_100_active = (float(getattr(fighter, "deku_charge_pct", 0.0)) >= 99.9) or (int(getattr(fighter, "deku_100_afterglow_ticks", 0)) > 0)
    if bank is not None and getattr(fighter.data, "id", "") == "deku" and deku_100_active and name not in ("win",):
        key_100 = ("deku_100", name, clip.index(t, u), fighter.facing < 0, int(fighter.t // 2) % 3)
        if not hasattr(bank, "_temp_cache"):
            bank._temp_cache = {}
        if key_100 not in bank._temp_cache:
            rig_100 = dict(fighter.data.rig)
            rig_100["hair"] = (64, 218, 255)
            rig_100["aura"] = (72, 220, 255)
            cw = rig_100.get("canvas_w", sprites.CW)
            if fighter.state == "attack" and fighter.move:
                keys_p = (fighter.data.poses.get(fighter.move.slot) or fighter.data.poses.get(fighter.move.pose)) or sprites.ATTACKS.get(sprites.pose_key_for(fighter.move)) or sprites.ATTACKS["punch_light"]
                f_idx = clip.index(t, u)
                u_frame = f_idx / max(1.0, len(clip.frames) - 1.0)
                pose_d = dict(sprites.sample(keys_p, u_frame))
            else:
                pose_d = (sprites.current_idle_pose(fighter.data, clip, t, u)
                          if name == "idle" else dict(sprites.full(sprites.STATIC.get(name, {}))))
            pose_d["deku_cowling"] = True
            pose_d["deku_fajin"] = True
            pose_d["deku_100_lightning"] = True
            pose_d["deku_lightning_seed"] = int(fighter.t // 2)
            surf_100 = sprites.render_pose(rig_100, pose_d, canvas=(cw, sprites.CH), anchor=(cw // 2, sprites.GY))
            if fighter.facing < 0:
                surf_100 = pygame.transform.flip(surf_100, True, False)
            bank._temp_cache[key_100] = surf_100
        fr = bank._temp_cache[key_100]
    elif bank is not None and getattr(fighter.data, "id", "") == "deku" and getattr(fighter, "deku_style", "ofa") == "shoot" and name not in ("win",):
        key_s = ("deku_shoot", name, clip.index(t, u), fighter.facing < 0)
        if not hasattr(bank, "_temp_cache"):
            bank._temp_cache = {}
        if key_s not in bank._temp_cache:
            rig_s = dict(fighter.data.rig)
            rig_s["aura"] = (75, 215, 255)
            cw = rig_s.get("canvas_w", sprites.CW)
            if fighter.state == "attack" and fighter.move:
                keys_p = (fighter.data.poses.get(fighter.move.slot) or fighter.data.poses.get(fighter.move.pose)) or sprites.ATTACKS.get(sprites.pose_key_for(fighter.move)) or sprites.ATTACKS["punch_light"]
                f_idx = clip.index(t, u)
                u_frame = f_idx / max(1.0, len(clip.frames) - 1.0)
                pose_d = dict(sprites.sample(keys_p, u_frame))
            else:
                pose_d = (sprites.current_idle_pose(fighter.data, clip, t, u, variant="shoot")
                          if name == "idle" else dict(sprites.full(sprites.STATIC.get(name, {}))))
            pose_d["deku_cowling"] = True
            pose_d["deku_fajin"] = True
            surf_s = sprites.render_pose(rig_s, pose_d, canvas=(cw, sprites.CH), anchor=(cw // 2, sprites.GY))
            if fighter.facing < 0:
                surf_s = pygame.transform.flip(surf_s, True, False)
            bank._temp_cache[key_s] = surf_s
        fr = bank._temp_cache[key_s]
    else:
        fr = clip.get(t, u, fighter.facing < 0)
    if fighter.state == "attack" and fighter.move and getattr(fighter.move, "amaterasu_bleed", False):
        fr = fr.copy()
        cx_f = fr.get_width() // 2 + fighter.facing * 5
        cy_f = sprites.GY - 66
        pygame.draw.line(fr, (12, 10, 16), (cx_f, cy_f), (cx_f - fighter.facing * 2, cy_f + 11), 3)
        pygame.draw.circle(fr, (12, 10, 16), (cx_f - fighter.facing * 2, cy_f + 12), 2)
    if getattr(fighter.data, "id", "") == "pucci" and getattr(fighter, "pucci_disc_landed_type", "") and fighter.state == "attack" and fighter.move:
        dk_l = str(getattr(fighter, "pucci_disc_landed_type", ""))
        keys_p = (fighter.data.poses.get(fighter.move.slot) or fighter.data.poses.get(fighter.move.pose)) or sprites.ATTACKS.get(sprites.pose_key_for(fighter.move)) or sprites.ATTACKS["punch_light"]
        pose_d = dict(sprites.sample(keys_p, max(0.0, min(1.0, float(u or 0.0)))))
        pose_d["stand_u"] = u
        pose_d["ws_disc_hand"] = dk_l
        pose_d["ws_disc_hit_landed"] = True
        pose_d["ws_disc_u"] = max(0.0, min(1.0, float(u or 0.0)))
        rig_pu = dict(fighter.data.rig)
        cw_pu = rig_pu.get("canvas_w", sprites.CW)
        surf_pu = sprites.render_pose(rig_pu, pose_d, canvas=(cw_pu, sprites.CH), anchor=(cw_pu // 2, sprites.GY))
        if fighter.facing < 0:
            surf_pu = pygame.transform.flip(surf_pu, True, False)
        return surf_pu
    if getattr(fighter.data, "id", "") == "sukuna" and getattr(fighter, "sukuna_dominant_timer", 0) > 0:
        fr = fr.copy()
        w_f, h_f = fr.get_size()
        cx_f = w_f // 2 + fighter.facing * 5
        cy_f = sprites.GY - 66
        # Intensifica marcas da testa e olhos no modo Sukuna Dominante
        pygame.draw.line(fr, (185, 24, 48), (cx_f - fighter.facing * 2, cy_f - 1), (cx_f + fighter.facing * 3, cy_f + 1), 2)
        for dy_s in (-6, -3):
            pygame.draw.line(fr, (12, 8, 16), (cx_f - 3, cy_f + dy_s), (cx_f + 3, cy_f + dy_s + 2), 2)
    if getattr(fighter, "mih_evolved", False) and getattr(getattr(fighter, "data", None), "id", "") == "pucci_lua_nova":
        rig_mh = dict(fighter.data.rig)
        is_evolving = bool(fighter.state == "attack" and fighter.move and getattr(fighter.move, "cmoon_evolve_mih", False))
        if is_evolving:
            rig_mh["skin"] = (252, 254, 255)
            rig_mh["hair"] = (255, 255, 255)
            rig_mh["torso"] = (248, 252, 255)
            rig_mh["under"] = (248, 252, 255)
            rig_mh["leg_up"] = (248, 252, 255)
            rig_mh["leg_lo"] = (248, 252, 255)
            rig_mh["boot"] = (240, 248, 255)
        cw_mh = rig_mh.get("canvas_w", sprites.CW)
        if fighter.state == "attack" and fighter.move:
            keys_p = (fighter.data.poses.get(fighter.move.slot) or fighter.data.poses.get(fighter.move.pose)) or sprites.ATTACKS.get(sprites.pose_key_for(fighter.move)) or sprites.ATTACKS["punch_light"]
            pose_d = dict(sprites.sample(keys_p, max(0.0, min(1.0, float(u or 0.0)))))
        else:
            pose_d = (sprites.current_idle_pose(fighter.data, clip, t, u)
                          if name == "idle" else dict(sprites.full(sprites.STATIC.get(name, {}))))
        pose_d["stand_u"] = u if fighter.state == "attack" and fighter.move else 0.0
        pose_d["mih_active"] = True
        surf_mh = sprites.render_pose(rig_mh, pose_d, canvas=(cw_mh, sprites.CH), anchor=(cw_mh // 2, sprites.GY))
        if is_evolving:
            # Ilumina diretamente os pixels opacos do personagem e do Stand (sem bloco/quadrado)
            mask_spr = pygame.mask.from_surface(surf_mh)
            glow_surf = mask_spr.to_surface(setcolor=(255, 255, 255, 225), unsetcolor=(0, 0, 0, 0))
            for ox_g, oy_g in ((-2, 0), (2, 0), (0, -2), (0, 2)):
                surf_mh.blit(glow_surf, (ox_g, oy_g))
            surf_mh.blit(glow_surf, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)
        if fighter.facing < 0:
            surf_mh = pygame.transform.flip(surf_mh, True, False)
        return surf_mh
    if getattr(fighter, "sage_petrified_timer", 0) > 0:
        mask_p = pygame.mask.from_surface(fr)
        stone_surf = mask_p.to_surface(setcolor=(138, 144, 154, 195), unsetcolor=(0, 0, 0, 0))
        fr = fr.copy()
        fr.blit(stone_surf, (0, 0))
        cx_st = fr.get_width() // 2
        cy_st = sprites.GY - 42
        pygame.draw.line(fr, (245, 224, 95), (cx_st - 6, cy_st - 14), (cx_st + 4, cy_st - 2), 2)
        pygame.draw.line(fr, (245, 224, 95), (cx_st + 4, cy_st - 2), (cx_st - 3, cy_st + 12), 2)
    if getattr(fighter, "vl_active", False) and getattr(getattr(fighter, "data", None), "id", "") == "ichigo":
        rig_vl = dict(fighter.data.rig)
        rig_vl["vasto_lorde_attire"] = True
        cw_vl = rig_vl.get("canvas_w", sprites.CW)
        if fighter.state == "attack" and fighter.move:
            keys_p = (fighter.data.poses.get(fighter.move.slot) or fighter.data.poses.get(fighter.move.pose)) or sprites.ATTACKS.get(sprites.pose_key_for(fighter.move)) or sprites.ATTACKS["punch_light"]
            pose_d = dict(sprites.sample(keys_p, max(0.0, min(1.0, float(u or 0.0)))))
        else:
            pose_d = (sprites.current_idle_pose(fighter.data, clip, t, u, variant="vasto")
                          if name == "idle" else dict(sprites.full(sprites.STATIC.get(name, {}))))
        surf_vl = sprites.render_pose(rig_vl, pose_d, canvas=(cw_vl, sprites.CH), anchor=(cw_vl // 2, sprites.GY))
        if fighter.facing < 0:
            surf_vl = pygame.transform.flip(surf_vl, True, False)
        return surf_vl
    if getattr(getattr(fighter, "data", None), "id", "") == "uryu":
        rig_ur = dict(fighter.data.rig)
        cw_ur = rig_ur.get("canvas_w", sprites.CW)
        if fighter.state == "attack" and fighter.move:
            keys_p = (fighter.data.poses.get(fighter.move.slot) or fighter.data.poses.get(fighter.move.pose)) or sprites.ATTACKS.get(sprites.pose_key_for(fighter.move)) or sprites.ATTACKS["punch_light"]
            pose_d = dict(sprites.sample(keys_p, max(0.0, min(1.0, float(u or 0.0)))))
        else:
            pose_d = (sprites.current_idle_pose(fighter.data, clip, t, u)
                          if name == "idle" else dict(sprites.full(sprites.STATIC.get(name, {}))))
        if fighter.state == "attack" and fighter.move and fighter.move.projectile is not None:
            pose_d["uryu_bow"] = True
        pose_d["uryu_cape"] = bool(name in ("dash", "backdash", "walk", "jump") or (fighter.state == "attack" and fighter.move))
        if getattr(fighter, "uryu_vollstandig_timer", 0) > 0:
            pose_d["uryu_vollstandig"] = True
            pose_d["uryu_bow"] = True
        surf_ur = sprites.render_pose(rig_ur, pose_d, canvas=(cw_ur, sprites.CH), anchor=(cw_ur // 2, sprites.GY))
        if getattr(fighter, "uryu_blut_timer", 0) > 0:
            pygame.draw.circle(surf_ur, (78, 206, 255), (cw_ur // 2, sprites.GY - 42), 34, 3)
        if fighter.facing < 0:
            surf_ur = pygame.transform.flip(surf_ur, True, False)
        return surf_ur
    if fighter.data.rig.get('luffy_base_rework') and fighter.state == 'attack' and fighter.move:
        from characters.luffy_base_rework import pose_at
        cw=sprites.clip_canvas_width(fighter.data.rig)
        fr=sprites.render_pose(fighter.data.rig,sprites.full(pose_at(fighter.data,fighter.move,fighter.move_f)),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    if getattr(getattr(fighter, "data", None), "id", "") == "luffy_gear4" and fighter.state == "attack" and fighter.move:
        rig_bm = dict(fighter.data.rig)
        rig_bm["canvas_w"] = 1380
        cw_bm = 1380
        keys_p = (fighter.data.poses.get(fighter.move.slot) or fighter.data.poses.get(fighter.move.pose)) or sprites.ATTACKS.get(sprites.pose_key_for(fighter.move)) or sprites.ATTACKS["punch_light"]
        mf_bm = float(getattr(fighter, "move_f", 0))
        st_bm = max(1.0, float(getattr(fighter.move, "startup", 6)))
        ac_bm = max(1.0, float(getattr(fighter.move, "active", 6)))
        rc_bm = max(1.0, float(getattr(fighter.move, "recovery", 8)))
        tot_bm = st_bm + ac_bm + rc_bm
        u_cur = max(0.0, min(1.0, mf_bm / tot_bm))
        pose_d = dict(sprites.sample(keys_p, u_cur))
        sl_bm_a = getattr(fighter.move, "slot", "")
        if sl_bm_a not in ("cr_sk", "air_d_hv"):
            tdx_px = max(56.0, min(1280.0, float(getattr(fighter, "bm_target_dx", 120.0))))
            tdy_px = float(getattr(fighter, "bm_target_dy", 0.0))
            target_stretch = max(1.8, min(18.5, (tdx_px - 14.0) / 30.0))
            if mf_bm < st_bm:
                ext_ratio = mf_bm / st_bm
            elif mf_bm <= st_bm + ac_bm:
                ext_ratio = 1.0
            else:
                ext_ratio = max(0.0, 1.0 - ((mf_bm - (st_bm + ac_bm)) / rc_bm))
            cur_stretch = 1.0 + (target_stretch - 1.0) * ext_ratio
            is_kick_bm = sl_bm_a in ("lk", "f_lk", "cr_lk", "air_lk")
            is_air_bm = sl_bm_a.startswith("air_")
            # Mantém os golpes no chão perfeitamente retos (90°) sem nunca entrar debaixo da terra
            if is_air_bm:
                ang_target = 90.0 - max(18.0, min(42.0, math.degrees(math.atan2(max(24.0, float(getattr(fighter, "alt", 40.0))), max(45.0, tdx_px)))))
            elif sl_bm_a == "cr_hv":
                ang_target = 158.0
            else:
                up_elev = math.degrees(math.atan2(max(0.0, tdy_px), max(50.0, tdx_px)))
                ang_target = 90.0 + min(45.0, up_elev)
            if is_kick_bm:
                pose_d["stretch_lf"] = max(float(pose_d.get("stretch_lf", 1.0)), cur_stretch)
                if ext_ratio > 0.2:
                    pose_d["leg_f"] = (ang_target, ang_target)
            else:
                pose_d["stretch_f"] = max(float(pose_d.get("stretch_f", 1.0)), cur_stretch)
                if float(pose_d.get("stretch_b", 1.0)) > 1.2 or sl_bm_a in ("hv", "sp", "f_sp", "cr_sp", "cr_ult", "air_sp", "sk_ult", "sp_ult", "air_sp_ult"):
                    pose_d["stretch_b"] = max(float(pose_d.get("stretch_b", 1.0)), cur_stretch * 0.94)
                if ext_ratio > 0.2:
                    pose_d["arm_f"] = (ang_target, ang_target)
                    if float(pose_d.get("stretch_b", 1.0)) > 1.5:
                        pose_d["arm_b"] = (ang_target, ang_target)
        if sl_bm_a in ("sk", "f_sk", "air_sk", "air_sk_ult"):
            pose_d["bm_curve_arm"] = True
            pose_d["bm_prog_k"] = min(1.0, max(0.15, mf_bm / max(1.0, st_bm + ac_bm * 0.55)))
            pose_d["bm_curve_amp"] = 26.0
        if sl_bm_a in ("sp", "sk_ult"):
            pose_d["bm_kong_organ_barrage"] = True
            pose_d["bm_colossal_fist"] = True
            pose_d["bm_barrage_phase"] = mf_bm * 0.92
        elif sl_bm_a in ("ult", "sp_ult", "air_sp_ult"):
            pose_d["bm_colossal_fist"] = True
        elif sl_bm_a in ("f_sp", "cr_sp", "air_sp"):
            pose_d["bm_kong_organ_barrage"] = True
            pose_d["bm_barrage_phase"] = mf_bm * 0.92
        surf_bm = sprites.render_pose(rig_bm, pose_d, canvas=(cw_bm, sprites.CH), anchor=(cw_bm // 2, sprites.GY))
        if fighter.facing < 0:
            surf_bm = pygame.transform.flip(surf_bm, True, False)
        return surf_bm
    if getattr(getattr(fighter, "data", None), "id", "") == "luffy_snakeman" and fighter.state == "attack" and fighter.move:
        sl_sn_a = getattr(fighter.move, "slot", "")
        if sl_sn_a != "sp_ult":

            rig_sn = dict(fighter.data.rig)
            rig_sn["canvas_w"] = 1380
            cw_sn = 1380
            keys_p = (fighter.data.poses.get(fighter.move.slot) or fighter.data.poses.get(fighter.move.pose)) or sprites.ATTACKS.get(sprites.pose_key_for(fighter.move)) or sprites.ATTACKS["punch_light"]
            mf_sn = float(getattr(fighter, "move_f", 0))
            st_sn = max(1.0, float(getattr(fighter.move, "startup", 6)))
            ac_sn = max(1.0, float(getattr(fighter.move, "active", 6)))
            rc_sn = max(1.0, float(getattr(fighter.move, "recovery", 8)))
            tot_sn = st_sn + ac_sn + rc_sn
            u_sn = max(0.0, min(1.0, mf_sn / tot_sn))
            pose_d = dict(sprites.sample(keys_p, u_sn))
            if getattr(getattr(fighter, "data", None), "id", "") == "luffy_snakeman" and sl_sn_a == "air_sk_ult":
                pose_d["hide_arms"] = True
                pose_d["stretch_f"] = 1.0
                pose_d["stretch_b"] = 1.0
                pose_d["fist_f"] = 0.0
                pose_d["fist_b"] = 0.0
                pose_d["bm_curve_arm"] = False
                pose_d["bm_kong_organ_barrage"] = False
                pose_d["bm_colossal_fist"] = False
                pose_d["lean"] = 10.0
            elif getattr(getattr(fighter, "data", None), "id", "") == "luffy_snakeman" and sl_sn_a in ("sk", "f_sk"):
                import math as _m_r
                _r_phase = ((max(0, int(getattr(fighter, "move_f", 0))) - max(0, int(getattr(fighter.move, "startup", 5)))) * 0.45) % 1.0
                _r_pulse = abs(_m_r.sin(_r_phase * _m_r.pi))
                _r_alt = abs(_m_r.sin((_r_phase + 0.5) * _m_r.pi))
                pose_d["arm_f"] = (-16.0 - 22.0 * _r_pulse, -16.0 - 22.0 * _r_pulse)
                pose_d["arm_b"] = (-12.0 - 22.0 * _r_alt, -12.0 - 22.0 * _r_alt)
                pose_d["stretch_f"] = 1.0 + 0.35 * _r_pulse
                pose_d["stretch_b"] = 1.0 + 0.35 * _r_alt

            if sl_sn_a not in ("f_lk", "cr_sk"):
                tdx_sn = max(56.0, min(1280.0, float(getattr(fighter, "sn_target_dx", 120.0))))
                tdy_sn = float(getattr(fighter, "sn_target_dy", 0.0))
                target_st_sn = max(1.8, min(18.5, (tdx_sn - 14.0) / 30.0))
                if mf_sn < st_sn:
                    ext_sn = mf_sn / st_sn
                elif mf_sn <= st_sn + ac_sn:
                    ext_sn = 1.0
                else:
                    ext_sn = max(0.0, 1.0 - ((mf_sn - (st_sn + ac_sn)) / rc_sn))
                cur_st_sn = 1.0 + (target_st_sn - 1.0) * ext_sn
                is_kick_sn = sl_sn_a in ("lk", "cr_lk", "air_lk")
                is_air_sn = sl_sn_a.startswith("air_")
                if is_air_sn:
                    ang_sn = 90.0 - max(18.0, min(42.0, math.degrees(math.atan2(max(24.0, float(getattr(fighter, "alt", 40.0))), max(45.0, tdx_sn)))))
                elif sl_sn_a == "cr_hv":
                    ang_sn = 158.0
                else:
                    up_sn = math.degrees(math.atan2(max(0.0, tdy_sn), max(50.0, tdx_sn)))
                    ang_sn = 90.0 + min(45.0, up_sn)
                if is_kick_sn:
                    pose_d["stretch_lf"] = max(float(pose_d.get("stretch_lf", 1.0)), cur_st_sn)
                    if ext_sn > 0.2:
                        pose_d["leg_f"] = (ang_sn, ang_sn)
                else:
                    pose_d["stretch_f"] = 1.0
                    pose_d["stretch_b"] = 1.0
                    if ext_sn > 0.2:
                        pose_d["arm_f"] = (ang_sn, ang_sn)
                    pose_d["sn_step_kink"] = True
                    pose_d["sn_prog_k"] = min(1.0, max(0.15, mf_sn / max(1.0, st_sn + ac_sn * 0.6)))
                    pat_map = {
                        "lp": (1, 10.0), "hv": (1, 22.0), "sp": (3, 24.0), "sk": (2, 24.0), "ult": (1, 30.0),
                        "f_lp": (1, 14.0), "f_hv": (1, 24.0), "f_sp": (3, 26.0), "f_sk": (2, 26.0), "f_ult": (1, 28.0),
                        "cr_lp": (2, 12.0), "cr_hv": (1, 24.0), "cr_sp": (3, 24.0), "cr_ult": (1, 28.0),
                        "air_lp": (2, 14.0), "air_hv": (2, 22.0), "air_d_hv": (2, 24.0), "air_sp": (3, 24.0),
                        "air_sk": (2, 24.0), "air_ult": (1, 28.0), "throw": (1, 18.0), "sk_ult": (3, 30.0),
                        "air_sk_ult": (3, 32.0), "air_sp_ult": (2, 32.0),
                    }
                    p_pat, p_amp = pat_map.get(sl_sn_a, (1, 20.0))
                    pose_d["sn_step_pat"] = p_pat
                    pose_d["sn_step_amp"] = p_amp
            surf_sn = sprites.render_pose(rig_sn, pose_d, canvas=(cw_sn, sprites.CH), anchor=(cw_sn // 2, sprites.GY))
            if fighter.facing < 0:
                surf_sn = pygame.transform.flip(surf_sn, True, False)
            return surf_sn
    if bank is not None and fighter.data.id in ("bills", 'iwan', 'helles', 'mosco', 'quitela', 'arak', 'champa', 'liquiir', 'sidra', 'rumoosh', 'belmod', 'giin', "whis", "vados", "awamo", "sour", "camparri", "cognac", "cukatail", "korn", "mojito", "kusu", "marcarita", "martinu", "obito", "tobi", "tobi_guerra", "aizen", "aizen_tybw") and fighter.state == "attack" and fighter.move:
        from renders.god_duo_render import attack_frame
        duo_frame = attack_frame(fighter, bank)
        if duo_frame is not None:
            return duo_frame
    if bank is not None and fighter.data.id == "baki" and fighter.state == "attack" and fighter.move:
        from renders.baki_render import attack_frame
        baki_frame = attack_frame(fighter, bank)
        if baki_frame is not None:
            return baki_frame
    if bank is not None and fighter.data.id == "mui_goku" and fighter.state == "attack" and fighter.move:
        from renders.mui_render import attack_frame
        mui_frame = attack_frame(fighter, bank)
        if mui_frame is not None:
            return mui_frame
    if fighter.data.id == "adam" and fighter.state == "attack" and fighter.move:
        from renders.adam_render import attack_frame
        fr = attack_frame(fr, fighter)
    return fr
