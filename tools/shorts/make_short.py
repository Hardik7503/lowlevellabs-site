"""Render one LowLevel Labs Short from a JSON spec.

usage:
  python3 make_short.py spec.json out_dir            # full render -> out_dir/<slug>.mp4
  python3 make_short.py spec.json out_dir --preview  # contact sheet of every beat -> out_dir/<slug>.preview.png

Spec format (see specs/example.json):
{
  "slug": "dma-basics",
  "title": "...  #embedded #shorts",          # <= 100 chars
  "description": "...",
  "beats": [ {"say": "narration for this beat", "els": [ ...elements... ]}, ... ]
}
Elements: kicker, h, p, code, bullets, flow, pair, blocks, gap  (see README.md)
Beat length = narration length + 0.6 s.  Target total 52-62 s.
"""
import json, os, sys, subprocess
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import engine
from PIL import Image

TTS_DIR = os.environ.get('KOKORO_DIR', os.path.expanduser('~/tts'))
VOICE, SPEED, SR = 'am_michael', 1.1, 44100

def ensure_model():
    os.makedirs(TTS_DIR, exist_ok=True)
    for f in ('kokoro-v1.0.onnx', 'voices-v1.0.bin'):
        p = os.path.join(TTS_DIR, f)
        if not os.path.exists(p) or os.path.getsize(p) < 1000000:
            subprocess.run(['curl', '-sSL', '-o', p, f'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/{f}'], check=True)

def outro():
    return {'say': 'Follow LowLevel Labs, for embedded in sixty seconds.', 'els': [
        {'t': 'kicker', 'text': 'Embedded in 60 seconds'},
        {'t': 'h', 'text': 'Follow *LowLevel Labs*', 'size': 92},
        {'t': 'p', 'text': 'Full deep-dives at *lowlevellabs.in*', 'size': 44}]}

def load(path):
    spec = json.load(open(path))
    if not spec.get('no_outro'): spec['beats'] = spec['beats'] + [outro()]
    assert len(spec['title']) <= 100, 'title over 100 chars'
    return spec

def preview(spec, out):
    from PIL import ImageDraw
    ims = []
    for i, b in enumerate(spec['beats']):
        b.setdefault('dur', 7)
        p = os.path.join(out, f'_pv{i}.png'); engine.frame(spec['beats'], i, 6.5, p)
        ims.append(Image.open(p).resize((270, 480)))
    sheet = Image.new('RGB', (270 * len(ims), 480))
    for i, im in enumerate(ims): sheet.paste(im, (i * 270, 0))
    dst = os.path.join(out, spec['slug'] + '.preview.png'); sheet.save(dst); return dst

def render(spec, out, seed):
    ensure_model()
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(TTS_DIR, 'kokoro-v1.0.onnx'), os.path.join(TTS_DIR, 'voices-v1.0.bin'))
    clips = []
    for b in spec['beats']:
        a, sr = k.create(b['say'], voice=VOICE, speed=SPEED, lang='en-us')
        nz = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, nz[0] - int(.03 * sr)):nz[-1] + int(.08 * sr)]
        a = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a)
        clips.append(a); b['dur'] = round(max(3.0, len(a) / SR + 0.6), 2)
    dur = sum(b['dur'] for b in spec['beats'])
    slug = spec['slug']; base = os.path.join(out, slug)
    assert engine.render(spec['beats'], base + '.silent.mp4') == 0
    subprocess.run(['python3', os.path.join(HERE, 'music.py'), base + '.music.wav', str(dur), str(seed)], check=True)
    m, _ = sf.read(base + '.music.wav'); n = len(m); vo = np.zeros(n); t0 = 0
    for b, a in zip(spec['beats'], clips):
        s = int((t0 + 0.15) * SR); e = min(n, s + len(a)); vo[s:e] += a[:e - s]; t0 += b['dur']
    vo = vo / np.max(np.abs(vo)) * 0.9
    env = np.convolve((np.abs(vo) > 0.02).astype(float), np.ones(int(0.3 * SR)) / (0.3 * SR), 'same')
    mix = m * (0.32 - 0.2 * np.clip(env * 3, 0, 1))[:, None] + vo[:, None]
    sf.write(base + '.mix.wav', mix / np.max(np.abs(mix)) * 0.95, SR)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', base + '.silent.mp4', '-i', base + '.mix.wav', '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-shortest', base + '.part.mp4'], check=True)
    os.replace(base + '.part.mp4', base + '.mp4')
    for ext in ('.silent.mp4', '.music.wav', '.mix.wav'): os.remove(base + ext)
    return base + '.mp4', dur

if __name__ == '__main__':
    spec = load(sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    if '--preview' in sys.argv: print(preview(spec, out))
    else:
        seed = sum(map(ord, spec['slug'])) % 4
        path, dur = render(spec, out, seed)
        print(json.dumps({'file': path, 'seconds': round(dur, 1), 'ok': 50 <= dur <= 65}))
