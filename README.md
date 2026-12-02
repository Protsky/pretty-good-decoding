# Pretty Good Decoding

Send pictures (and very short videos) **as sound** — through a speaker and a microphone,
a radio voice channel, or an SDR recording — and get them back even when the signal is
**weaker than the noise**.

*Italiano più sotto.*

## What it does

- Turns an image into a ~60 s audio file (2.25 kHz wide, fits a voice/SSB channel).
- The receiver finds the signal on its own (unknown start time, frequency offset, clock drift),
  copes with room echo, radio fading and dropped audio samples.
- The image is sent in layers: a weak signal gives a smaller, rougher picture, a strong one
  gives full quality.
- Every layer is protected by a CRC: **it never shows you an invented picture**. If nothing
  can be verified, nothing is written.
- Several recordings of the same transmission can be combined to go below the noise even further.

## Install

Python 3.12 or newer.

```bash
pip install -r requirements.txt
```

`ffmpeg` is needed only for video. `sounddevice` is needed only for `record.py`.

## Use

All commands run from the `pgd` folder.

**Make the sound file from a picture:**

```bash
python pgd.py encode photo.jpg out.wav --target 0
```

Play `out.wav` from any device (phone, radio, computer) and record it on the other side.

**Decode a recording:**

```bash
python pgd.py decode recording.wav received.png
```

**Combine several recordings of the same transmission:**

```bash
python pgd.py decode rec1.wav rec2.wav rec3.wav received.png
```

**Try it without any hardware (adds noise for you, SNR in dB):**

```bash
python pgd.py sim photo.jpg -9 test.wav --target -10
```

**Record from the computer microphone** (stop with Ctrl-C):

```bash
python record.py recording.wav
```

**Video** (32 frames, 128×128):

```bash
python pgd.py encode clip.mp4 out.wav --video --target -5
```

```bash
python pgd.py decode recording.wav received.mp4
```

**RTL-SDR IQ recordings** (`.cu8` from `rtl_sdr`, or IQ WAV from SDR++/SDR#). Tune 25 kHz below
the transmitter's USB frequency:

```bash
python iq.py decode capture.cu8 --rate 240000 --offset 25000 received.png
```

## Choosing `--target`

`--target` is the signal-to-noise ratio (in 2500 Hz) you expect. Lower = more robust, less detail.

| `--target` | Works down to about | Picture size | Typical use |
|---|---|---|---|
| `5` | +5 dB | ~23 kB | clean link, best quality |
| `0` | 0 dB | ~10 kB | phone → computer in a room |
| `-10` | −10 dB | ~1.2 kB | very quiet / far away |
| `-20` | −20 dB | ~130 B | thumbnail, deep noise |
| `-25` | needs several recordings combined | ~100 B | below −25 dB |

- Default: layered, so the quality drops in steps when the signal is weaker than planned.
- `--mono`: all power in one layer. Better quality at the target, but nothing below it.

## Tips for a speaker → microphone test

- Phone about 1 m from the computer, lying still, notifications off.
- Medium or even low volume is fine: in our tests a barely audible signal still decoded.
- Start recording a few seconds before playing; the silence is found automatically.

## Measured results (honest summary)

- Phone → laptop through the air, profile `0` at very low volume: full image (10 182 / 10 182 bytes),
  about 38 dB PSNR, decoded in ~16 s. At even lower volume profile `0` failed and profile `-10`
  still delivered a recognisable image (27.6 dB) with the signal ~6 dB *below* the noise.
- In simulation (24 test images, paired tests): profile `-20 --mono` decodes 24/24 at −20 dB;
  combining 8 recordings works down to about −27/−28 dB; no false images on pure noise.
- No real radio transmission has been tested yet.

## How it works (short)

Wavelet image coder with embedded bit-planes → turbo code (CCSDS polynomials) with a CRC per
layer → superimposed layers with successive cancellation → chirp multicarrier (DAFT) audio
with a superimposed pilot. The receiver uses coherent pilot acquisition, list decoding checked
by the CRC, a long-echo equaliser and gap-aware timing recovery.

## License

MIT — see `LICENSE`.

---

## Italiano

**Pretty Good Decoding** trasforma un'immagine in circa 60 secondi di suono e la ricostruisce dalla
registrazione, anche quando il segnale è più debole del rumore. Ogni parte è verificata: se il segnale
non basta, non inventa nulla.

1. Installa: `pip install -r requirements.txt` (Python 3.12+).
2. Crea il suono (dalla cartella `pgd`): `python pgd.py encode foto.jpg out.wav --target 0`
3. Fallo suonare (telefono, radio, computer) e registralo dall'altra parte, per esempio con
   `python record.py registrazione.wav`.
4. Decodifica: `python pgd.py decode registrazione.wav ricevuta.png`

Con segnale debole usa `--target -10` o `--target -20`: immagine più piccola ma più robusta.
Più registrazioni della stessa trasmissione si possono decodificare insieme per scendere ancora sotto il rumore.
