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
| `5` | +5 dB | ~24 kB | clean link, best quality |
| `0` | 0 dB | ~10.6 kB | phone → computer in a room |
| `-10` | −10 dB | ~1.35 kB | very quiet / far away |
| `-20` | −20 dB | ~145 B | thumbnail, deep noise |
| `-25` | needs several recordings combined | ~110 B | below −25 dB |

- Default: layered, so the quality drops in steps when the signal is weaker than planned.
- `--mono`: all power in one layer. Better quality at the target, but nothing below it.

## Tips for a speaker → microphone test

- Phone about 1 m from the computer, lying still, notifications off.
- Medium or even low volume is fine: in our tests a barely audible signal still decoded.
- Start recording a few seconds before playing; the silence is found automatically.

## Version 2: what changed and what it is worth

Two changes, both measured on the same simulated channels (random start, ±40 Hz offset, ±40 ppm clock drift),
old and new receiver side by side (`tools/bench.py`), with the version 1 picture sizes:

- **Channel code**: the CCSDS-polynomial turbo code + repetition is replaced by a **polar code with CRC-aided
  list decoding** (list 32, Gaussian-approximation construction, 2^15 with repetition or 2^18 punctured).
  The 32-bit CRC per layer is unchanged: still no invented pictures.
- **Cyclic prefix reuse**: the receiver adds the clean part of each symbol's cyclic prefix to the symbol tail,
  recovering energy that was thrown away (up to +0.23 dB). Receiver-only.

| Test | Version 1 | Version 2 |
|---|---|---|
| `-20 --mono`, AWGN: SNR for 50 % complete pictures | −20.6 dB | **−21.15 dB** (+0.55 dB) |
| `-20 --mono`: Eb/N0 at 50 % (all overheads: pilot, prefix, CRC, unknown time/frequency/clock) | +0.87 dB | **+0.32 dB** |
| `-10` layered at −11 dB: bytes recovered (PSNR) | 104 B (15.8 dB) | **864 B (20.7 dB)** |
| `0` layered at −1 dB: bytes recovered (PSNR) | 967 B (21.9 dB) | **2319 B (24.4 dB)** |
| `-10 --mono`, HF fading (2 paths, 0.5 Hz Doppler) at −9 dB: complete pictures | 0 % | **75 %** |

The margin gained is then spent on **larger pictures at the same `--target`**: +10 % bytes at −20…−5 dB,
+3…4 % at 0 and +5 dB. Checked: `-20 --mono` now carries 147 B (was 133 B) and still decodes 12/12 at −20 dB
(50 % at −20.75 dB); `-10 --mono` carries 1666 B (was 1524 B) and decodes 12/12 at −10.5 dB.

Code alone (known channel, `tools/genie.py`): the polar code beats the old turbo code by 0.25 dB on the 133-byte
layer and by 0.1–0.17 dB on 1.5–4.5 kB layers. Version 2 cannot decode version 1 recordings by default:
use `--turbo` for those (and to transmit to a version 1 receiver).

How far from the theoretical limit (`-20 --mono`, 1064 payload bits in 60 s): the Shannon limit is
Eb/N0 = −1.59 dB; the fixed overheads cost 0.76 dB (10 % pilot 0.46, unused prefix 0.17, CRC 0.13), so a perfect
code and receiver would sit near −0.8 dB. Version 2 is at +0.32 dB. For comparison, FT8 decodes 77 bits at
−21 dB in 12.6 s, i.e. Eb/N0 ≈ +5 dB.

## Measured results (honest summary)

- Phone → laptop through the air, profile `0` at very low volume: full image (10 182 / 10 182 bytes),
  about 38 dB PSNR, decoded in ~16 s. At even lower volume profile `0` failed and profile `-10`
  still delivered a recognisable image (27.6 dB) with the signal ~6 dB *below* the noise.
- In simulation (24 test images, paired tests): profile `-20 --mono` decodes 24/24 at −20 dB;
  combining 8 recordings works down to about −27/−28 dB; no false images on pure noise.
- No real radio transmission has been tested yet.

## How it works (short)

Wavelet image coder with embedded bit-planes → polar code with a CRC per layer (list decoding;
`--turbo`: the version 1 turbo code with CCSDS polynomials) → superimposed layers with successive
cancellation → chirp multicarrier (DAFT) audio with a superimposed pilot. The receiver uses coherent
pilot acquisition, cyclic-prefix energy reuse, list decoding checked by the CRC, a long-echo equaliser
and gap-aware timing recovery.

**Benchmarks** (from the repository root):

```bash
python tools/bench.py -20 1 -21.5,-21,-20.5 12 photo.png
```

```bash
PGD_CODE=turbo PGD_FOLD=off python tools/bench.py -20 1 -21.5,-21,-20.5 12 photo.png
```

The second line runs the version 1 code and receiver for comparison. `tools/genie.py` measures the
channel code alone.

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

**Versione 2**: codice polare con decodifica a lista (al posto del turbo) e riuso dell'energia del prefisso
ciclico in ricezione. Misurato: +0,55 dB sul profilo `-20 --mono` (50 % di immagini complete a −21,15 dB invece
di −20,6 dB), 864 byte invece di 104 sul profilo `-10` a −11 dB, 75 % di immagini complete invece di 0 % con
fading HF a −9 dB. Il margine guadagnato diventa immagini più grandi a parità di `--target` (+10 % di byte
sotto −5 dB, +3…4 % sopra). Le registrazioni della versione 1 si decodificano con `--turbo`.
