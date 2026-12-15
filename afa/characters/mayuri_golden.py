from characters.mayuri import build as build_mayuri

def build():
    c=build_mayuri()
    c.id='mayuri_golden'
    c.name='Mayuri Kurotsuchi'
    c.title='Traje luminoso'
    c.accent=(255,235,133)
    c.rig.update(mayuri_skin='golden')
    return c
