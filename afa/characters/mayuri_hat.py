from characters.mayuri import build as build_mayuri

def build():
    c=build_mayuri()
    c.id='mayuri_hat'
    c.name='Mayuri Kurotsuchi'
    c.title='Chapéu assimétrico · venenos'
    c.accent=(180, 129, 255)
    c.rig.update(mayuri_skin='hat')
    return c
