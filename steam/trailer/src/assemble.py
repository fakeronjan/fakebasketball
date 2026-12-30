import json, subprocess, sys, os
# shots.json: {"SHOT": "frames/00012.png" or "title.png"}
shots = json.load(open('shots.json')); M = json.load(open('marks.json')); B = M['beat']
FPS = 30; segs = []; i = 0
os.makedirs('clips', exist_ok=True)
for s in M['marks']:
    names = s['shots']; per = s['beats'] / len(names)
    for k, nm in enumerate(names):
        start = s['start'] + k * per * B; dur = per * B
        if s is M['marks'][-1] and k == len(names) - 1: dur += 0.9   # let the last note ring
        segs.append((nm, start, dur))
files = []
for idx, (nm, start, dur) in enumerate(segs):
    nfr = round((start + dur) * FPS) - round(start * FPS)
    out = f'clips/{idx:02d}.mp4'; files.append(out)
    vf = "scale=1920:1080:flags=lanczos,format=yuv420p"
    if nm in ('TITLE', 'END'):
        vf += f",fade=t=in:st=0:d=0.6" if nm == 'TITLE' else f",fade=t=out:st={dur-1.2:.2f}:d=1.2"
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-i', shots[nm], '-frames:v', str(nfr), '-vf', vf,
                    '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-pix_fmt', 'yuv420p', '-r', str(FPS), out], check=True)
open('clips/list.txt', 'w').write(''.join(f"file '{os.path.basename(f)}'\n" for f in files))
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', 'clips/list.txt', '-i', 'score.wav',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-af', 'afade=t=out:st=57.0:d=1.0', '-shortest', '-movflags', '+faststart', 'trailer.mp4'], check=True)
print('\n'.join(f'{n:12s} {s:6.2f} {d:5.2f}' for n, s, d in segs))
