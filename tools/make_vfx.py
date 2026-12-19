"""Build original, uncompressed RGBA masks and Stellaris particle definitions."""
from pathlib import Path
from math import cos, sin, pi
from PIL import Image, ImageDraw, ImageFilter, ImageChops

out = Path(__file__).resolve().parents[1]/'MCO/gfx/particles/mco'
out.mkdir(parents=True, exist_ok=True)

def mask(name):
    image = Image.new('L',(1024,1024))
    pen = ImageDraw.Draw(image)
    def ring(radius,start,end,width,level):
        pen.arc((512-radius,512-radius,512+radius,512+radius),start,end,fill=level,width=width)
    if name=='globe':
        # Orthographic graticule on the front hemisphere with a tilted polar axis.
        def project(lon,lat):
            x,y,z=cos(lat)*sin(lon),sin(lat),cos(lat)*cos(lon)
            return (512+416*x,512+416*(y*cos(.29)-z*sin(.29)))
        for i in range(-5,6):
            pen.line([project(i*pi/12,j*pi/180) for j in range(-89,90)],145,4)
        for i in range(-4,5):
            pen.line([project(j*pi/180,i*pi/10) for j in range(-90,91)],205 if i==0 else 125,5)
        ring(420,0,360,9,245)
        for i in range(0,360,15):
            ring(449,i,i+10,4,185)
        for a,b in [(-3,1),(1,-2),(4,0),(0,2),(-1,-1)]:
            x,y=project(a*pi/12,b*pi/10)
            pen.rectangle((x-10,y-10,x+10,y+10),255)
    elif name=='scan':
        for i in range(0,360,90):
            ring(425,i,i+58,10,220)
            ring(425,i+62,i+69,16,255)
            ring(388,i+14,i+81,4,172)
        for i in range(0,360,5):
            ring(456,i,i+1,24 if i%30==0 else 8,220)
    else:
        pen.rectangle((260,260,764,764),255)
        pen.rectangle((348,348,676,676),75)
    alpha=ImageChops.add(image,image.filter(ImageFilter.GaussianBlur(14)))
    alpha=ImageChops.add(alpha,image.filter(ImageFilter.GaussianBlur(32)))
    side=64 if name=='bit' else 512
    alpha=alpha.resize((side,side),Image.Resampling.LANCZOS)
    # Premultiplied white so both additive and alpha-aware blending have clear corners.
    Image.merge('RGBA',(alpha,)*4).save(out/f'{name}.dds')

for shape in ('globe','scan','bit'):
    mask(shape)

def layer(label,texture,color,amount,rate,life,size,spin,velocity=0):
    r,g,b,a=color
    return f''' subsystem = {{
  name = "{label}"
  max_amount = {amount}
  slave_particles = 0
  sort = "depth"
  emitter_type = "point"
  local_space = yes
  billboard = yes
  texture = {{
   file = "gfx/particles/mco/{texture}.dds"
   x = 1
   y = 1
   shader = "ParticleAdditive"
  }}
  color = {{ x = {r} y = {g} z = {b} alpha = {a},fade }}
  position = {{ x = 0 y = 0 z = 0 }}
  start = 0
  duration = -1
  emitter_yaw = {{ 0 0 }}
  emitter_pitch = {{ 0 0 }}
  velocity_pitch = {{ 0 90 }}
  velocity_yaw = {{ 0 180 }}
  velocity = {{ {velocity} 0 }}
  life = {{ {life} 0 }}
  emission = {rate}
  size = {{ {size} 0 }}
  rotation = {{ 0 0 }}
  rotation_speed = {{ {spin} 0 }}
 }}
'''

def particle(name,layers):
    (out/f'{name}.asset').write_text(f'''particle = {{
 name = "mco_{name}_particles"
{layers} animation = {{
  name = "fade"
  start = 0
  duration = 1
  repeat = no
  minValue = 0
  maxValue = 1
  curve = {{ 0 0 0.15 1 0.70 1 1 0 }}
  op = "MUL"
  time = "life"
 }}
}}
''')

particle('scan',layer('Sweep','scan',(45,219,255,185),2,1,1.5,7,42)
         +layer('Return','scan',(60,115,245,135),2,1,1.5,5.8,-28)
         +layer('Packets','bit',(55,230,255,220),24,12,2,.34,75,2.6))
particle('echo',layer('Projection','globe',(30,201,242,175),2,.5,4,7,0)
         +layer('Index','scan',(68,145,255,120),2,.5,4,8.6,-9)
         +layer('Drift','bit',(100,242,255,185),8,2,4,.26,20,1.25))

# Contact sheet of the game's actual texture layers, independent of Stellaris.
def preview():
    from PIL import ImageFont, ImageOps
    import random
    rng=random.Random(341)
    page=Image.new('RGB',(1200,590),'#060d1c')
    draw=ImageDraw.Draw(page)
    for _ in range(650):
        x,y=rng.randrange(1200),rng.randrange(590)
        v=rng.randrange(30,136)
        draw.point((x,y),(v,v,min(v+32,255)))
    for i,title in enumerate(['Digitizing','Digital Echo']):
        center=(300+i*600,281)
        def sprite(shape,diameter,color,angle=0,x=0,y=0):
            alpha=Image.open(out/f'{shape}.dds').getchannel('A').resize((diameter,diameter),Image.Resampling.LANCZOS)
            if angle:
                alpha=alpha.rotate(angle,Image.Resampling.BICUBIC)
            tile=ImageOps.colorize(alpha,(0,0,0),color)
            box=(center[0]+x-diameter//2,center[1]+y-diameter//2)
            base=page.crop((*box,box[0]+diameter,box[1]+diameter))
            page.paste(ImageChops.add(base,tile),box)
        if i==0:
            sprite('scan',420,(45,219,255),20)
            sprite('scan',348,(60,115,245),-12)
        else:
            sprite('globe',420,(30,201,242))
            sprite('scan',516,(52,108,194),-9)
        for _ in range(24 if not i else 8):
            a=rng.random()*2*pi
            r=rng.randint(70,228)
            sprite('bit',20 if not i else 16,(70,200,244),rng.randrange(90),int(r*cos(a)),int(r*sin(a)))
        draw.text((center[0],544),title,font=ImageFont.truetype('DejaVuSans.ttf',26),fill='#c0ebff',anchor='mm')
    draw.text((600,36),'M C O    /    P A R T I C L E   P R E V I E W',font=ImageFont.truetype('DejaVuSans.ttf',15),fill='#7ca8cc',anchor='mm')
    dest=Path(__file__).resolve().parents[1]/'dist'
    dest.mkdir(exist_ok=True)
    page.save(dest/'MCO-VFX.png')

if __name__=='__main__':
    preview()
