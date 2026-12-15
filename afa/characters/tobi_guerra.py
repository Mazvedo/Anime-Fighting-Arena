from characters.obito import build as base

def build():
    c=base(); c.id='tobi_guerra'; c.name='Tobi (Guerra)'; c.title='Máscara branca · Guerra Ninja'; c.accent=(116,107,165)
    c.rig.update(war_mask=True, canvas_w=280)
    return c
