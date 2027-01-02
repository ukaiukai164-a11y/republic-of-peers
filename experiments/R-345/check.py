"""Offline fixture-only differential decode. Run from a reviewed checkout."""
import base64
import hashlib
import io
import json
import subprocess
import sys
from pathlib import Path

import PIL
from PIL import Image, ImageOps, PngImagePlugin

PINS = {
    343: '146110069f1a8350f29d1e7c3955540c6b89b473f4c730d0ceef5a8023a0da3f',
    344: '0ead9f74978fd8ebecd8585f42dc361e8f482763c919a6549318baea1e87bbad',
}
BRIDGE = """
const {script, data, names} = JSON.parse(require('node:fs').readFileSync(0,'utf8'))
const src = Uint8Array.from(Buffer.from(data,'base64'))
const d = {}, blobs = new Map(), outputs = []
let n = 0
const URL = {createObjectURL:b=>{blobs.set(++n,b);return n}, revokeObjectURL:k=>blobs.delete(k)}
const document = {getElementById:k=>d[k]??={removeAttribute(p){delete this[p]}}}
require('node:vm').runInNewContext(script,{document,window:{},URL,ArrayBuffer,Blob})
async function run(){
 for(let mask=1;mask<(1<<names.length);mask++){
  d.file.files=[{size:src.length,arrayBuffer:async()=>src.slice().buffer}]
  await d.file.onchange()
  names.forEach((k,j)=>{
   if(d[k].disabled)throw Error('fixture marker missing')
   d[k].checked=Boolean(mask&(1<<j))
   d[k].onchange()
  })
  d.make.onclick()
  if(d.save.hidden||blobs.size!==1)throw Error('no prepared copy')
  outputs.push(Buffer.from(await blobs.get(d.save.href).arrayBuffer()).toString('base64'))
  d.clear.onclick()
  if(blobs.size)throw Error('not cleared')
 }
 console.log(JSON.stringify(outputs))
}
run().catch(()=>{process.exitCode=1})
"""


def pinned(page, digest):
    if hashlib.sha256(page).hexdigest() != digest:
        raise ValueError('page pin')
    html = page.decode()
    assert html.count('<script>') == html.count('</script>') == 1
    return html.split('<script>')[1].split('</script>')[0]


def fixture(png):
    img = Image.new('RGBA' if png else 'RGB', (9, 5))
    for x in range(9):
        for y in range(5):
            rgb = (30*x, 60*y, 12*(x+y))
            img.putpixel((x, y), rgb + ((30*x,) if png else ()))
    buf = io.BytesIO()
    if png:
        meta = PngImagePlugin.PngInfo()
        meta.add_text('A', 'one')
        meta.add_text('B', 'two', zip=True)
        meta.add_itxt('C', '例')
        img.save(buf, 'PNG', pnginfo=meta)
    else:
        exif = Image.Exif()
        exif[274] = 6
        img.save(buf, 'JPEG', progressive=False, exif=exif, comment=b'example')
    return buf.getvalue()


def pixels(image):
    return image.size, image.mode, image.tobytes()


def decode(data, png, mask):
    with Image.open(io.BytesIO(data)) as image:
        assert image.format == ('PNG' if png else 'JPEG')
        assert image.size == (9, 5)
        image.load()
        if png:
            assert image.mode == 'RGBA' and image.getextrema()[3] == (0, 240)
            expected = {'A': 'one', 'B': 'two', 'C': '例'}
            assert image.text == {k: v for j, (k, v) in enumerate(expected.items())
                                  if not mask & (1 << j)}
        else:
            assert image.mode == 'RGB'
            assert image.getexif().get(274) == (None if mask & 1 else 6)
            assert ('exif' in image.info) == (not mask & 1)
            assert image.info.get('comment') == (None if mask & 2 else b'example')
        return pixels(image), pixels(ImageOps.exif_transpose(image))


def main():
    if not __debug__:
        raise RuntimeError('assertions required')
    root = Path(__file__).resolve().parents[2]
    pages = {k: (root / 'guides' / f'R-{k}' / 'index.html').read_bytes() for k in PINS}
    scripts = {k: pinned(pages[k], v) for k, v in PINS.items()}
    try:
        pinned(pages[343], PINS[344])
    except ValueError:
        pass
    else:
        raise AssertionError('wrong pin accepted')
    print(sys.version.split()[0], PIL.__version__, subprocess.check_output(
        ['node', '--version'], text=True).strip())
    for k, script in scripts.items():
        png = k == 343
        names = ['tEXt', 'zTXt', 'iTXt'] if png else ['Exif', 'COM']
        src = fixture(png)
        raw, oriented = decode(src, png, 0)
        assert oriented[0] == ((9, 5) if png else (5, 9))
        with Image.open(io.BytesIO(src)) as altered:
            altered.putpixel((1, 1), (255,)*len(altered.mode))
            assert pixels(altered) != raw
        request = dict(script=script, data=base64.b64encode(src).decode(), names=names)
        outputs = json.loads(subprocess.check_output(
            ['node', '-e', BRIDGE], input=json.dumps(request).encode(), timeout=10))
        assert len(outputs) == (1 << len(names))-1
        for mask, encoded in enumerate(outputs, 1):
            data = base64.b64decode(encoded, validate=True)
            assert 0 < len(data) < len(src)
            copy, display = decode(data, png, mask)
            assert copy == raw
            assert display == (raw if not png and mask & 1 else oriented)
            print(k, mask, len(copy[2]), 'bytes equal; oriented', display[0])
    print('10 comparisons passed; wrong pin and two pixel changes detected')


if __name__ == '__main__':
    main()
