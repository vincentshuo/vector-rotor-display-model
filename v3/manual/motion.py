"""Render the v3 README loop directly from the assembly meshes. Distances in mm."""
from PIL import Image, ImageDraw, ImageFont
from art import M, Y, Z, a, full, home, np, render, temp
from functools import lru_cache
import math
import json
import sys

W, H, split = 1080, 512, 696
ink, gray, accent = '#142839', '#435d71', '#e64d16'
light, mint = '#ddeaf3', '#65e2d1'
output = home/'output/VR3-motion.gif'
detents = json.loads((home.parent/'audit/envelope.json').read_text())['detents']


@lru_cache(None)
def font(size, name):
    return ImageFont.truetype('C:/Windows/Fonts/'+name+'.ttf', size)


def backdrop():
    y, x = np.indices((H, W))
    shade = 15*np.exp(-((x-320)/370)**2-((y-180)/240)**2)
    shade -= 48*np.exp(-((x-360)/132)**2-((y-387)/30)**2)
    rgb = np.clip(shade[:, :, None]+[219, 227, 233], 0, 255)
    rgb[:, split:] = [18, 35, 50]
    im = Image.fromarray(rgb.astype('uint8'))
    d = ImageDraw.Draw(im)
    for xx in range(split+12, W, 20):
        for yy in range(72, 430, 20):
            d.point((xx, yy), '#3d5263')
    d.line((28, 427, split-27, 427), fill='#afc0ce')
    d.line((split+25, 427, W-25, 427), fill='#425969')
    return im


bg = backdrop()


def frame(angle):
    im = bg.copy()
    d = ImageDraw.Draw(im)
    def text(x, y, title, size, col=ink, anchor='lm', face='arialbd'):
        d.text((x, y), title, font=font(size, face), fill=col, anchor=anchor)

    u = 10*math.sin(math.radians(angle))
    parts = full(angle)
    # All four shrouds, including their lugs. No bounding box fit per frame.
    rings = np.concatenate([M[k].reshape(-1, 3)@q+p for k, p, q, _ in parts if k == 14])
    sx, sz = np.ptp(rings, axis=0)[[0, 2]]
    if angle in (-60, 0, 60):
        ref = min(detents, key=lambda row: abs(row['u']-u))
        assert np.allclose([sx, sz], [ref['ring_span_X'], ref['ring_span_Z']], atol=.002)
    def draw_model(pos, size, view, up, centre, scale, objects):
        layer, project = render(objects, view, *size, 2, up, framing=(a(centre), scale))
        x0, y0, x1, y1 = layer.getbbox()
        assert min(x0,y0,layer.width-x1,layer.height-y1) > 2, (angle,pos,'clipping')
        layer = layer.resize(size, Image.Resampling.LANCZOS)
        im.paste(layer, pos, layer)
        return lambda p: project(p)+pos

    d.rectangle((28, 23, 36, 46), fill=accent)
    text(48, 35, 'VR-QUAD', 26)
    text(185, 35, 'V3', 25, accent)
    text(split-28, 35, 'KINEMATIC MODEL', 17, gray, 'rm', 'consolab')
    text(split+25, 35, 'TOP VIEW', 18, light)
    text(W-24, 35, 'X / Z', 18, mint, 'rm', 'consolab')
    main = draw_model((1, 52), (694, 374), (.12, .32, 1), Y, (0,-2,0), 2.00, parts)
    # Highlight the sliding finger pad, while the stand and the airframe remain fixed.
    x, y = main([0, u-46, 46])
    d.ellipse((x-9, y-9, x+9, y+9), outline='#ff763f', width=2)
    x = round(x-49)
    d.line((x,y-20,x,y+20),fill='#ff763f',width=3)
    for v in (-1,1):
        d.polygon([(x,y+v*26),(x-6,y+v*16),(x+6,y+v*16)], fill='#ff763f')

    cx, cy, scale = 888, 245, 1.09
    plan = draw_model((cx-158, cy-158), (316,316), Y, -Z, (0,0,0), scale, parts)
    for k, pos, _, _ in parts:
        if k == 's20':
            x, y = np.rint(plan(pos)).astype(int)
            group_a = pos[0]*pos[2] > 0
            d.ellipse((x-11, y-11, x+11, y+11), fill='#ff8651' if group_a else mint, outline=ink)
            text(x, y, 'A' if group_a else 'B', 15, ink, 'mm')
    left, right = round(cx-sx*scale/2), round(cx+sx*scale/2)
    top, bottom = round(cy-sz*scale/2), round(cy+sz*scale/2)
    for x0, i in [(left,1),(right,-1)]:
        for y0, j in [(top,1),(bottom,-1)]:
            d.line([(x0+13*i,y0),(x0,y0),(x0,y0+13*j)], fill=mint, width=2)
    d.line((left,top-11,right,top-11), fill='#528d93')
    d.line((left-11,top,left-11,bottom), fill='#528d93')
    for x0 in (left,right):
        d.line((x0,top-15,x0,top-7),fill=mint,width=2)
    for y0 in (top,bottom):
        d.line((left-15,y0,left-7,y0),fill=mint,width=2)
    text(cx,top-27,'X',17,mint,'mm','consolab')
    text(left-25,cy,'Z',17,mint,'mm','consolab')

    text(28,452,'SLIDER',16,gray,face='consolab')
    text(28,483,('0.00' if not angle else f'{u:+.2f}')+' mm',25)
    text(260,452,'DIAGONAL A',16,gray,face='consolab')
    text(260,483,('0' if not angle else f'{angle:+.0f}')+'°',26,accent)
    text(487,452,'DIAGONAL B',16,gray,face='consolab')
    text(487,483,('0' if not angle else f'{-angle:+.0f}')+'°',26,'#006d6b')
    text(split+25,452,'DUCT SPAN   X × Z',16,mint,face='consolab')
    text(split+25,483,f'{sx:.1f} × {sz:.1f} mm',25,light)
    return im


if __name__ == '__main__':
    if '--preview' in sys.argv:
        for t in (0, 60, -60, 32):
            frame(t).save(temp/f'hero{t}.png')
    else:
        # Ease into the three detents. Reuse the same projections on the return.
        steps = 22
        angles = [30*(1-math.cos(math.pi*i/steps)) for i in range(steps+1)]
        tiles = {t:frame(t) for t in angles+[-x for x in angles[1:]]}
        # A shared palette keeps still surfaces from flickering.
        sample = Image.new('RGB', (W, H*7))
        for i, t in enumerate((0, 60, -60, angles[7], -angles[9], angles[16], -angles[18])):
            sample.paste(tiles[t], (0, H*i))
        palette = sample.quantize(colors=224, method=Image.Quantize.MEDIANCUT)
        quant = {t:im.quantize(palette=palette,dither=Image.Dither.NONE) for t,im in tiles.items()}
        cycle = angles+angles[-2:0:-1]
        cycle += [-x for x in cycle]
        # Skip static pixels between frames, retaining the background and typography.
        # Start tilted so a still preview also shows the linkage at work.
        cycle = cycle[steps:]+cycle[:steps]
        frames = []
        previous = None
        for t in cycle:
            pixels = np.asarray(quant[t])
            tile = quant[t].copy()
            if previous is not None:
                tile.paste(255, mask=Image.fromarray(pixels == previous))
            frames.append(tile)
            previous = pixels
        frames[0].save(output, save_all=True, append_images=frames[1:], loop=0,
                       duration=[850 if abs(t)==60 else 500 if t==0 else 60 for t in cycle],
                       optimize=False, disposal=1, transparency=255)
        with Image.open(output) as gif:
            assert gif.n_frames == len(cycle)
            for i, t in enumerate(cycle):
                gif.seek(i)
                assert np.array_equal(np.asarray(gif.convert('RGB')), np.asarray(quant[t].convert('RGB'))), i
        print(output, output.stat().st_size)
