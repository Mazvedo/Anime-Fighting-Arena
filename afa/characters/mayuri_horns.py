from characters.mayuri import build as build_mayuri

def build():
    c=build_mayuri()
    c.id='mayuri_horns'
    c.name='Mayuri Kurotsuchi'
    c.title='Coifas douradas · venenos'
    c.accent=(205, 174, 72)
    c.rig.update(mayuri_skin='horns')
    return c
