from characters.mayuri import build as build_mayuri

def build():
    c=build_mayuri()
    c.id='mayuri_hood'
    c.name='Mayuri Kurotsuchi'
    c.title='Capuz dourado · venenos'
    c.accent=(190, 155, 68)
    c.rig.update(mayuri_skin='hood')
    return c
