#!/usr/bin/env python3
"""Pretty Good Decoding (pgd) - pictures, telemetry and commands as sound, below the noise.

  pgd.py info                                                 profiles, sizes, telemetry room
  pgd.py scan long.wav outprefix [--key key.bin] [--listen]   find every frame in a long recording

Pictures (about 60 s of audio each):
  pgd.py encode photo.jpg out.wav [--target -10] [--mono] [--papr 5] [--tlm TEXT|@file]
  pgd.py encode clip.mp4 out.wav --video [--target -10]       32 frames 128x128 (2 per s), mono mode
  pgd.py decode rec1.wav [rec2.wav ...] out.png|out.mp4        several WAVs = recordings combined
  pgd.py sim photo.jpg|clip.mp4 SNR test.wav [--target -10] [--mono|--video] [--fading] [--tlm ...]
                                                               adds noise for you (SNR in 2500 Hz)
  --target  -20 -15 -10 -5 0 5, or -25 = deep (strong pilot, made for combining recordings)
  --mono    all power on one working point (no margin below the target)
  --tlm     telemetry carried inside the picture signal (no extra air time); decode prints it.
            With --key the telemetry also carries a 64-bit HMAC tag that decode verifies, and
            starts with ACK=N, the last command accepted on this side (key.bin.last)
  --freq HZ in decode: expected offset if the oscillator is calibrated (search +-2 Hz instead of +-60; offsets up to +-400 Hz are found first by a wide pilot search)
  --turbo   version 1 channel code (old recordings / version 1 receivers); default: polar code

Short messages and authenticated commands (16 bytes in one 60 s frame, ~8 dB below the most robust picture):
  pgd.py keygen key.bin                                       shared ground/probe key (32 random bytes)
  pgd.py cmd "COMMAND" out.wav --key key.bin [--ctr N]        authenticated command: max 7 bytes,
                                                               64-bit HMAC-SHA256 tag, anti-replay counter
  pgd.py beacon "V=7.9" out.wav --key key.bin                 probe -> ground: authenticated telemetry beacon,
                                                               max 7 bytes, never accepted as a command
  pgd.py msg "text" out.wav                                   plain message, max 15 bytes (CRC-32)
  pgd.py decode rec.wav [...] out.png [--key key.bin]         verifies commands; rejects replays (key.bin.last)
  --listen  in decode: look only for messages/commands (probe side: faster, fewer false alarms)
  --json    in decode/scan: one JSON object per frame (type, counter, text, telemetry, auth status, SNR...)
"""
import sys, numpy as np, source as S, modem as Mo, modem2 as M2
from scipy.io import wavfile
from scipy.signal import resample_poly
from math import gcd
def rd(p):
    fs,w=wavfile.read(p)
    if np.issubdtype(w.dtype,np.integer) and w.size:
        full=np.iinfo(w.dtype).max; clip=np.mean(np.abs(w.astype(float))>=full-1)
        if clip>.001: print(f'warning: {p}: {100*clip:.1f} % of samples clipped; lower the recording level',file=sys.stderr)
    w=w.astype(float); w=w.mean(1) if w.ndim>1 else w
    if len(w)<fs: raise ValueError(f'{p}: {len(w)/max(fs,1):.2f} s of audio; a transmission lasts about 60 s')
    if not np.all(np.isfinite(w)): raise ValueError(f'{p}: invalid samples (NaN or infinite)')
    if not np.any(w): raise ValueError(f'{p}: the recording is silent')
    g=gcd(fs,Mo.FS); w=resample_poly(w,Mo.FS//g,fs//g) if fs!=Mo.FS else w
    return w/(np.sqrt(np.mean(w**2))+1e-12)
def wr(p,w): wavfile.write(p,Mo.FS,(w/np.abs(w).max()*.9*32767).astype(np.int16))
def frames(p,fps=2,t0=0):
    """32 fotogrammi 128x128 dal video (ffmpeg)"""
    import subprocess
    cmd=['ffmpeg','-v','error','-ss',str(t0),'-i',p,'-vf',f"fps={fps},crop='min(iw,ih)':'min(iw,ih)',scale=128:128:flags=area,format=rgb24",'-frames:v','32','-f','rawvideo','-']
    b=np.frombuffer(subprocess.run(cmd,capture_output=True,check=True).stdout,np.uint8).reshape(-1,128,128,3)
    if len(b)<32: b=np.concatenate([b,np.repeat(b[-1:],32-len(b),0)])
    return b
def _atomic(path,text):
    import os; tmp=path+'.tmp'
    with open(tmp,'w') as f: f.write(text); f.flush(); os.fsync(f.fileno())
    os.replace(tmp,path)
def _read_int(path):
    import os
    if not os.path.exists(path): return 0
    try: return int(open(path).read().strip())
    except ValueError: sys.exit(f'{path} is corrupted: fix or delete it')
def _opt(a,name,conv=str,default=None):
    if name not in a: return default
    i=a.index(name)
    if i+1>=len(a): sys.exit(f'{name} needs a value')
    v=a[i+1]; del a[i:i+2]
    try: return conv(v)
    except ValueError: sys.exit(f'bad value for {name}: {v}')
def _load_key(path):
    import os
    try: k=open(path,'rb').read()
    except OSError as e: sys.exit(f'cannot read key: {e}')
    if len(k)<16: sys.exit('key too short (at least 16 bytes; use: pgd.py keygen key.bin)')
    if os.name=='posix' and os.stat(path).st_mode&0o077: print(f'warning: {path} is readable by other users (chmod 600 {path})',file=sys.stderr)
    return k
EV={}; JSON=False      # --json: one JSON object per frame instead of text
def say(_m,_err=False,/,**kw):
    EV.update(kw)
    if not JSON: print(_m,file=sys.stderr if _err else sys.stdout)
def emit():
    import json
    if JSON and EV: print(json.dumps(EV),flush=True)
    EV.clear()
def report(keyf):
    """after a receive: print telemetry; handle a message/command (True if the frame was one)"""
    if Mo.RX_MSG is not None:
        j,raw,dom=Mo.RX_MSG; c,txt=M2.msg_parse(raw,j==15); show=txt.decode(errors='replace'); base=dict(text=show,data_hex=txt.hex())
        if j==14: say(f'message (CRC-32 checked, not authenticated): {show}',type='message',authenticated=False,**base); return True
        if dom=='bcn':
            lf=keyf+'.blast'; last=_read_int(lf)
            if c<=last: say(f'beacon authentic but OLD: counter {c} <= {last} (replayed or delayed): {show}',type='beacon',authenticated=True,counter=c,status='old',**base); return True
            _atomic(lf,str(c)); say(f'BEACON (authenticated, counter {c}): {show}',type='beacon',authenticated=True,counter=c,status='new',**base); return True
        lf=keyf+'.last'; last=_read_int(lf)
        if c<=last: say(f'authentic command REJECTED: counter {c} <= {last} (replay)',True,type='command',authenticated=True,counter=c,status='rejected-replay',**base); return 'rejected'
        _atomic(lf,str(c)); say(f'COMMAND ACCEPTED (authenticated, counter {c}): {show}',type='command',authenticated=True,counter=c,status='accepted',**base); return True
    if Mo.RX_TLM_DATA is not None:
        st={None:'CRC-32 checked, not authenticated' if Mo.RX_TLM!=2 else 'authenticated frame, but no --key to verify it',True:'AUTHENTIC',False:'TAG MISMATCH: do not trust'}[Mo.RX_TLM_OK]
        t=Mo.RX_TLM_DATA; say(f'telemetry ({st}): {t.decode(errors="replace")}',telemetry=t.decode(errors='replace'),telemetry_hex=t.hex(),
            telemetry_auth={None:None,True:'authentic',False:'mismatch'}[Mo.RX_TLM_OK] if Mo.RX_TLM==2 else 'none')
    return False
def main():
    a=sys.argv[1:]
    papr=_opt(a,'--papr',float,5.); target=_opt(a,'--target',int,-10); freq=_opt(a,'--freq',float)
    tlm=_opt(a,'--tlm'); keyf=_opt(a,'--key'); ctr=_opt(a,'--ctr',int)
    fl={f:(f in a) for f in('--fading','--mono','--video','--turbo','--listen','--json')}; a=[x for x in a if x not in fl]
    if keyf: Mo.KEY=_load_key(keyf)
    if fl['--turbo']: Mo.CODE='turbo'
    global JSON; JSON=fl['--json']
    if fl['--listen']: M2.PROFS[:]=list(M2.MSGP)      # probe: look only for messages and commands
    if freq is not None:
        import eqlong; eqlong.FC=freq
    if tlm is not None:
        try: Mo.TLM=open(tlm[1:],'rb').read() if tlm.startswith('@') else tlm.encode()
        except OSError as e: sys.exit(f'cannot read telemetry: {e}')
        if not 0<len(Mo.TLM)<=255: sys.exit('telemetry must be 1..255 bytes')
    cmd=a[0] if a else ''
    if cmd=='info':
        print('profile            bytes  layers  telemetry in layer 0 (max; 8 B less with --key)')
        for t in M2.TARGETS[:6]+[-25]:
            for mono in((False,True) if t!=-25 else (False,)):
                j=6 if t==-25 else M2.TARGETS.index(t)+(8 if mono else 0); sz=M2.setp(j)
                nm=('--target -25 (deep)' if t==-25 else f'--target {t}'+(' --mono' if mono else '')); print(f'{nm:<19}{sum(sz):>6}  {len(sz):>6}  {min(max(sz[0]-1,0),255):>10} B' + ('   combine several recordings' if t==-25 else ''))
        print(f'msg                {M2.MSG_B-1:>6}       1                            plain text, CRC-32')
        print(f'cmd                {M2.CMD_MAX:>6}       1                            64-bit HMAC, anti-replay counter')
        print('each frame lasts about 60 s; measured 50 % points: -20 --mono about -21.0 dB, cmd about -29.2 dB (SNR in 2500 Hz)'); return
    if cmd in('encode','sim') and Mo.KEY is not None:     # probe side: acknowledge the last accepted command
        import os
        if os.path.exists(keyf+'.last'):
            ack=f'ACK={_read_int(keyf+".last")};'.encode(); Mo.TLM=ack+(Mo.TLM or b'')
            if len(Mo.TLM)>255: sys.exit('telemetry plus acknowledgement longer than 255 bytes')
        Mo.TLM_AUTH=bool(Mo.TLM)
    if cmd=='keygen' and len(a)==2:
        import os
        if os.path.exists(a[1]): sys.exit(f'{a[1]} exists: refusing to overwrite a key')
        fd=os.open(a[1],os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'wb') as f: f.write(os.urandom(32))
        print(f'key written to {a[1]} (mode 600). Copy it to the probe and the ground station over a secure path; never transmit it.'); return
    if cmd in('cmd','msg','beacon') and len(a)==3:
        txt=a[1].encode(); c=None
        if cmd!='msg':
            if Mo.KEY is None: sys.exit(f'{cmd} needs --key key.bin')
            cf=keyf+('.ctr' if cmd=='cmd' else '.bctr'); c=ctr if ctr is not None else _read_int(cf)+1
            if c<=_read_int(cf) and ctr is not None: print(f'warning: counter {c} not above the last one sent; the probe will reject it',file=sys.stderr)
        try: x=M2.transmit_msg(txt,c,papr,'bcn' if cmd=='beacon' else 'cmd')
        except ValueError as e: sys.exit(str(e))
        z=np.zeros(Mo.FS//2); wr(a[2],np.r_[z,x,z])
        if c is not None: _atomic(cf,str(max(c,_read_int(cf))))
        print(f"{ {'cmd':'command','beacon':'beacon','msg':'message'}[cmd] } of {len(txt)} bytes"+(f', counter {c}' if c else '')+f' -> {a[2]} ({len(x)/Mo.FS:.0f} s)'); return
    if cmd=='scan' and len(a)==3:          # long continuous recording: every frame found, once
        import gaps, hashlib
        try: w=rd(a[1])
        except (OSError,ValueError) as e: sys.exit(f'cannot read recording: {e}')
        win,hop=95*Mo.FS,35*Mo.FS; seen=set(); found=0; pos=list(range(0,max(len(w)-win,0)+1,hop))
        if pos[-1]+win<len(w): pos.append(max(len(w)-win,0))
        for k,p0 in enumerate(pos):
            seg=w[p0:p0+win]; seg=seg/(np.sqrt(np.mean(seg**2))+1e-12)
            im,n,al,rx,log,gi=gaps.receive_auto([seg])
            if Mo.RX_MSG is not None: key=('m',)+tuple(Mo.RX_MSG)
            elif im is not None: key=('i',hashlib.sha256(im.round().astype(np.uint8).tobytes()).hexdigest()[:16])
            else: continue
            if key in seen: continue
            seen.add(key); found+=1; say(f'--- frame {found}, window starting at {p0/Mo.FS:.0f} s',frame=found,window_start_s=round(p0/Mo.FS,1))
            if not report(keyf) and im is not None:
                out=f'{a[2]}_{found}.png'; from PIL import Image; Image.fromarray(im.round().astype(np.uint8)).save(out)
                say(f'{n}/{sum(Mo.SIZES)} bytes verified -> {out}',type='picture',bytes_verified=n,bytes_total=int(sum(Mo.SIZES)),complete=bool(al),output=out)
            emit()
        if not JSON: print(f'{found} frame(s) found in {len(w)/Mo.FS:.0f} s of audio')
        return
    video=fl['--video']; mono=fl['--mono'] or video
    if len(a)<3 or cmd not in('encode','decode','sim') or target not in M2.TARGETS[:6]+[-25]: sys.exit(__doc__)
    if cmd=='decode':
        from PIL import Image
        import gaps
        try: ws=[rd(p) for p in a[1:-1]]
        except (OSError,ValueError) as e: sys.exit(f'cannot read recording: {e}')
        im,n,al,rx,log,gi=gaps.receive_auto(ws)
        r_=report(keyf)
        if r_: emit(); sys.exit(1 if r_=='rejected' else 0)
        if gi: say(f"gap mode: {gi['segmenti']} audio segments stitched together",gap_segments=gi['segmenti'])
        recs=[]
        shf=getattr(gaps.receive_auto,'shifts',[])+[0.]*len(rx)
        for p,r,f0 in zip(a[1:-1],rx,shf):
            pr=('deep' if r.j in(6,7) else f'{M2.TARGETS[r.j%8]} dB'+(' mono' if r.j>=8 else '')) if r.j in M2.PROFS[:13] else '?'
            snr=float(10*np.log10(r.snr)) if hasattr(r,'snr') and r.snr>0 else None
            off=float(r.sync[0])+f0; recs.append(dict(file=p,profile=pr,offset_hz=round(off,2),snr_db=None if snr is None else round(snr,1)))
            say(f'{p}: profile {pr}, offset {off:+.2f} Hz'+(f', SNR {snr:.1f} dB' if snr is not None else ''),recordings=recs)
        if im is None:
            if JSON: EV.update(type='none'); emit(); sys.exit(1)
            sys.exit('no layer passed its CRC: no picture written')
        say(f'{n}/{sum(Mo.SIZES)} bytes verified, analog residual: {"yes" if (al and Mo.A_AN>0) else "no"}, long equaliser: {"yes" if "lungo" in log else "no"}',
            type='picture',bytes_verified=n,bytes_total=int(sum(Mo.SIZES)),complete=bool(al),output=a[-1])
        if a[-1].endswith('.mp4'):
            import vid3 as V, eqlong, subprocess
            v=V.synth(eqlong.receive.last,16,2).round().astype(np.uint8).repeat(3,1).repeat(3,2)
            subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{v.shape[2]}x{v.shape[1]}','-r','6','-i','-','-pix_fmt','yuv420p',a[-1]],input=v.tobytes(),check=True)
        else: Image.fromarray(im.round().astype(np.uint8)).save(a[-1])
        emit()
    else:
        try:
            if video:
                import vid3 as V; x=M2.transmit(None,target,papr,True,coef=V.analyze(frames(a[1]),16,2))
            elif target==-25: x=M2.transmit_deep(S.load(a[1]),papr)
            else: x=M2.transmit(S.load(a[1]),target,papr,mono)
        except ValueError as e: sys.exit(str(e))
        except OSError as e: sys.exit(f'cannot read input: {e}')
        if cmd=='encode': z=np.zeros(Mo.FS//2); wr(a[2],np.r_[z,x,z])
        else:
            import channel as C
            try: snr=float(a[2])
            except ValueError: sys.exit('sim: SNR must be a number (dB in 2500 Hz)')
            wr(a[3],C.apply(x,snr,1,df=15,ppm=20,fade=(.001,.5) if fl['--fading'] else None))
if __name__=='__main__': main()
