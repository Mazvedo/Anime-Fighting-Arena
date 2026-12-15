"""Fixed-tick timing for the fictional arcade assists."""
LIFE = {"misa": 68, "rem": 64, "police": 72}
WINDOWS = {"misa": (24, 34, 44), "rem": (20, 29, 38, 47), "police": (24, 34, 44, 54)}

def active_window(kind, age):
    return next((i for i, start in enumerate(WINDOWS.get(kind, ())) if start <= age < start+3), -1)

def progress(age, start, end):
    t=max(0., min(1., (age-start)/max(1,end-start)))
    return t*t*(3-2*t)
