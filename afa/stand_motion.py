"""Shared visual-only Stand travel, in normalized startup/active/recovery time."""
import math

STAND_FLAGS = ('diavolo_stand','kira_stand','jotaro_stand','dio_stand','josuke_stand','giorno_stand','jolyne_stand','gappy_stand','johnny_stand','polnareff_stand','pucci_stand','pucci_lua_stand','cmoon_stand','valentine_stand')

def is_stand(rig):
    return any(rig.get(k) for k in STAND_FLAGS)

def smooth(t):
    t=max(0.,min(1.,float(t)))
    return t*t*(3.-2.*t)

def travel(u):
    u=max(0.,min(1.,float(u)))
    if u<1/3: return smooth(3*u)
    if u<2/3: return 1.
    return smooth(3*(1-u))

def position(pose, back, front, front_y=-17., rest_y=-10.):
    u=pose.get('stand_u',pose.get('jo_u',pose.get('g_u',pose.get('j_u',0.))))
    w=travel(u)
    # Slight upward arc while crossing; no change to collision or move timing.
    return back+(front-back)*w, rest_y+(front_y-rest_y)*w-5*math.sin(math.pi*w)
