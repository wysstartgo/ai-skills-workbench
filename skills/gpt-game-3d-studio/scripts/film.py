"""Frame-exact local rough cut and delivery audit with FFmpeg (or imageio-ffmpeg)."""
import argparse, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path


def executable():
    binary = os.getenv('STUDIO_FFMPEG') or shutil.which('ffmpeg')
    if binary:
        return binary
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def run(args):
    result = subprocess.run([executable(), '-nostdin', '-hide_banner', '-nostats', '-xerror', '-n',
                             '-protocol_whitelist', 'file,pipe'] + list(map(str, args)),
                            capture_output=True, text=True, timeout=int(os.environ.get('STUDIO_FILM_TIMEOUT','900')))
    if result.returncode:
        raise ValueError(result.stderr[-900:])
    return result.stderr


def read_plan(path):
    rows = json.loads(path.read_text())
    end = 0
    for i, row in enumerate(rows):
        if type(row['first']) != int or type(row['end']) != int or row['first'] != end or row['end'] <= end:
            raise ValueError(f'Shot {i+1}: gap, overlap or invalid range')
        end = row['end']
        if row.get('n',end-row['first']) != end-row['first']:
            raise ValueError(f'Shot {i+1}: n mismatch')
    if not end:
        raise ValueError('Empty plan')
    return rows


def audit(file, fps, frames, audio, output_name=None):
    # Decode both streams. Showinfo measures presentation times, including across cuts.
    log = run(['-i', file.resolve(), '-map','0:v:0','-map','0:a:0?', '-vf','showinfo',
               '-fps_mode','passthrough','-f','null','-'])
    pts = [float(t) for t in re.findall(r'\bn:\s*\d+\s+pts:.*?pts_time:\s*([-+e.\d]+)',log)]
    if not pts:
        raise ValueError('No decodable video timestamps')
    meta = log.split('Stream mapping:')[0]
    has_audio = bool(re.search(r'Stream #.*?Audio:',meta))
    dims = re.search(r'Video:.*?\b(\d{2,5}x\d{2,5})\b',meta)
    issues = []
    if frames is not None and len(pts)!=frames:
        issues.append('frame count mismatch')
    if audio and not has_audio:
        issues.append('no audio stream')
    drift = max(abs((t-pts[0])*fps-i) for i,t in enumerate(pts))
    if drift > .15 or any(a >= b for a,b in zip(pts,pts[1:])):
        issues.append('unexpected presentation timestamps')
    report = dict(file=output_name or file.name,frames=len(pts),seconds=round(pts[-1]-pts[0]+1/fps,4),
                  size=dims[1] if dims else None,audio_stream=has_audio,
                  expected_fps=fps,max_offset_frames=round(drift,4),issues=issues)
    print(json.dumps(report,ensure_ascii=False))
    if issues:
        raise ValueError(', '.join(issues))


def assemble(args, rows):
    if args.file.exists():
        raise ValueError('Output exists')
    with tempfile.TemporaryDirectory(dir=args.file.parent) as tmp:
        root=Path(tmp)
        for i,row in enumerate(rows):
            src=(args.plan.parent/row['clip']).resolve(strict=True)
            count=row['end']-row['first']
            offset=float(row.get('in_seconds',0))
            if offset<0:
                raise ValueError('Negative trim')
            vf=f'fps={args.fps},scale={args.size}:force_original_aspect_ratio=decrease,pad={args.size}:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p'
            run(['-ss',offset,'-i',src,'-map','0:v:0','-an','-vf',vf,'-frames:v',count,
                 '-c:v','libx264','-crf',16,root/f'{i}.mp4'])
        manifest=root/'clips.txt'
        manifest.write_text(''.join(f'file {i}.mp4\n' for i in range(len(rows))))
        cmd=['-f','concat','-safe',1,'-i',manifest]
        if args.mix:
            cmd+=['-i',args.mix.resolve(strict=True),'-map','0:v:0','-map','1:a:0','-c:a','aac',
                  '-ar',48000,'-af','apad','-t',rows[-1]['end']/args.fps]
        out=root/'rough.mp4'
        run(cmd+['-c:v','copy','-movflags','+faststart',out])
        audit(out,args.fps,rows[-1]['end'],bool(args.mix),args.file.name)
        with args.file.open('xb') as f, out.open('rb') as src:
            shutil.copyfileobj(src,f)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['cut','audit'])
    p.add_argument('file',type=Path)
    p.add_argument('--plan',type=Path)
    p.add_argument('--fps',type=int,default=30)
    p.add_argument('--size',default='1920:1080')
    p.add_argument('--mix',type=Path)
    p.add_argument('--audio',action='store_true')
    a=p.parse_args()
    if a.fps<=0 or not re.fullmatch(r'\d+:\d+',a.size):
        p.error('Check fps/size')
    rows=read_plan(a.plan) if a.plan else []
    if a.action=='cut':
        if not rows or (a.audio and not a.mix):
            p.error('cut requires --plan, audio requires --mix')
        assemble(a,rows)
    else:
        audit(a.file,a.fps,rows[-1]['end'] if rows else None,a.audio)


if __name__=='__main__':
    try:
        main()
    except (ValueError, KeyError, OSError, TypeError, ImportError, subprocess.TimeoutExpired) as e:
        sys.exit(str(e))
