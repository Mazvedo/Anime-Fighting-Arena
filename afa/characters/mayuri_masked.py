from characters.mayuri import build as build_mayuri

def build():
    c=build_mayuri()
    c.id='mayuri_masked'
    c.name='Mayuri Kurotsuchi'
    c.title='Máscara azul de combate'
    c.accent=(66, 214, 255)
    c.rig.update(mayuri_skin='masked')
    return c
