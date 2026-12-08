# Pretty Good Decoding

Send pictures (and very short videos) **as sound** — through a speaker and a microphone,
a radio voice channel, or an SDR recording — and get them back even when the signal is
**weaker than the noise**. Telemetry rides inside the picture signal for free, and short
authenticated commands go the other way, to the probe, at even lower signal levels.


## What it does

- Turns an image into a ~60 s audio file (2.25 kHz wide, fits a voice/SSB channel).
- The receiver finds the signal on its own (unknown start time, frequency offset, clock drift),
  copes with room echo, radio fading, dropped audio samples, in-band whistles or carriers and clicks.
- The image is sent in layers: a weak signal gives a smaller, rougher picture, a strong one
  gives full quality.
- Every layer is protected by a CRC: **it never shows you an invented picture**. If nothing
  can be verified, nothing is written.
- Several recordings of the same transmission can be combined to go below the noise even further.
- **Telemetry** (up to 255 bytes) travels inside the picture signal: no extra air time, no extra
  energy, and it sits in the most robust layer, so it usually arrives even when the picture does not.
- **Commands to the probe**: 16-byte frames that decode about 8 dB below the most robust picture,
  authenticated with a 64-bit HMAC-SHA256 tag and protected against replay.

## Install

Python 3.12 or newer.

```bash
pip install -r requirements.txt
```

`pytest` is needed only for the tests. `ffmpeg` is needed only for video. `sounddevice` is needed only for `record.py`.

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

**Add telemetry to a picture** (text, or `@file` for binary data):

```bash
python pgd.py encode photo.jpg out.wav --target -10 --tlm "T=21.4C V=7.92 MODE=SCI"
```

`decode` prints `telemetry: ...` when the frame carries it.

**Send a command to the probe** (the same key must be on both sides):

```bash
python pgd.py keygen key.bin
```

```bash
python pgd.py cmd "PWR ON" cmd.wav --key key.bin
```

On the probe side:

```bash
python pgd.py decode recording.wav out.png --key key.bin --listen
```

It prints `COMMAND ACCEPTED (authenticated, counter N): PWR ON`, or rejects the frame. `--listen` makes the
receiver look only for messages and commands: same sensitivity, about half the time on frames it cannot decode.
A plain, unauthenticated short message (up to 15 bytes, CRC-32 only) is `python pgd.py msg "hello" msg.wav`.

For a long, continuous recording (a probe that is always listening), `scan` finds every frame in it, once each:

```bash
python pgd.py scan long.wav found --key key.bin --listen
```

It decodes 95 s windows every 35 s (about 40 s of computing per window on one core), prints commands, messages
and telemetry, and saves pictures as `found_N.png`.

Add `--json` to `decode`, `scan` or `iq.py decode` for one JSON object per frame (type, counter, text and hex
data, telemetry and its authentication status, SNR, offset), for ground-station software; the exit code is 1 when
nothing was decoded or a command was rejected.

**Telemetry without a picture, at the lowest energy** (probe → ground beacon, 7 bytes, same 16-byte frame as a
command, so it decodes at the same −29 dB):

```bash
python pgd.py beacon "V=7.9" beacon.wav --key key.bin
```

The ground prints `BEACON (authenticated, counter N): V=7.9`, or flags it as old if the counter does not move
forward. Beacons use their own HMAC domain: a recorded beacon can never be replayed to the probe as a command.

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

`python pgd.py info` lists every profile with its size and the room for telemetry in its most robust layer.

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

## Telemetry and commands

**Telemetry (downlink).** The picture stream becomes `[n][n bytes of telemetry][picture]`. The receiver
learns that telemetry is present from the CRC-32 of layer 0, which is computed with a different seed:
no flag bits, and frames without telemetry are bit-identical to version 2. Telemetry costs n+1 bytes of
the picture budget (20 bytes = 1.5 % of the `-10` profile) and exactly the same energy per bit as the
picture. In the layered profiles it lands in layer 0, the most robust one, so housekeeping data survives a
link far too weak for the picture.
If the telemetry is cut by a lost layer it is dropped, never shown partially.
With `--key key.bin` at encode time the telemetry also carries a 64-bit HMAC-SHA256 tag (8 more bytes,
signalled by a third CRC seed); `decode --key key.bin` prints `AUTHENTIC` or `TAG MISMATCH`, so spoofed
housekeeping data cannot pass for the probe's own.
On the probe, `encode --key key.bin` also starts the telemetry with `ACK=N;`, the counter of the last command
it accepted: the ground station gets an authenticated acknowledgement with every picture, at no extra cost.

Measured (`tools/bench.py` with `PGD_TLM`, 8 channels per point, 19 bytes of telemetry):

| Profile | SNR | Telemetry intact | Picture |
|---|---|---|---|
| `-10` layered | −19 dB (9 dB below its target) | 8/8 | only the first 28 bytes (thumbnail) |
| `-10` layered | −21 dB | 0/8 (the signal can no longer be found) | — |
| `-20 --mono` | −20.5 dB | 8/8 | 8/8 complete (147 B) |

**Commands (uplink).** One 60 s frame carries 16 bytes; the profile is signalled by the pilot's cover
code (15 = authenticated command, 14 = plain message), so there is no header either:

```
counter (4 B) | length (1 B) | command (up to 7 B) | tag, high half (4 B)  +  tag, low half (4 B, in place of the CRC)
```

- The 64-bit tag is HMAC-SHA256 (domain-separated) over counter and command, with a 32-byte pre-shared
  key. It also does the CRC's job inside the list decoder (list 512 for short blocks), so authentication
  costs 32 bits over a plain CRC-32 frame.
- Forgery: an accepted frame must match all 64 tag bits; with 512 list candidates the chance per frame is
  below 3·10⁻¹⁷. Corrupted frames are rejected the same way, never "repaired" into another command.
- Replay: the counter must be strictly greater than the last accepted one (`key.bin.last`, written
  atomically). The sender keeps its own counter in `key.bin.ctr`.
- The key file is created with mode 600 and never overwritten. Commands are authenticated, not
  encrypted: anyone can read them, nobody without the key can make the probe accept one.
- Not covered: confidentiality (nothing is encrypted), jamming, and replay of an old *telemetry* frame
  (put a time or a sequence number in the telemetry; the `ACK=N` field already moves forward with every
  accepted command). Commands and telemetry use separate HMAC domains, so one can never be passed off as the
  other. Keep the key off any shared or synced folder; anyone holding it can command the probe.

Measured in simulation (random start, ±40 Hz offset, ±40 ppm clock drift, `tools/bench_msg.py`,
12 channels per point):

| SNR in 2500 Hz | −28 dB | −29 dB | −30 dB |
|---|---|---|---|
| commands accepted | 92 % | 58 % | 8 % |
| wrong or forged commands accepted | 0 | 0 | 0 |

The 50 % point is about −29.2 dB, **8 dB below the most robust single-recording picture** (`-20 --mono`,
about −21.0 dB with the current receiver). Received energy per frame at that point: E/N0 ≈ 22.5 dB, i.e. Eb/N0 ≈ +1.5 dB per payload bit.
The best any code and receiver could do with 160 bits in this frame (finite-length normal approximation, 50 %
success) is 20.2 dB, so the whole system sits 2.3 dB from that bound. Of these, 1.55 dB is the pilot (30 % of
the power, needed to find the signal with unknown time, frequency and clock) and 0.17 dB the unused cyclic
prefix: the code and the receiver together lose about 0.6 dB.

Repeating a command and combining the recordings works, but with losses: 3 repeats at −31 dB gave 1/4, and so
did 6 repeats at −33 dB, because each repeat still estimates its own channel at its own, very low, level. Three repeats at −31 dB cost the same energy as one frame at −26.2 dB,
which always decodes, so for the lowest energy send once, at the needed level; repeat only when the
transmitter's peak power is the limit.

**Channel estimate at very low SNR.** The receiver estimates the channel on up to 28 delay taps. At −29 dB the
old per-tap Wiener shrinkage let noise through on the empty taps (relative estimate error −3 to −6 dB, about
1 dB of loss). Taps are now kept only if their power clears a threshold set from the averaging length (Gamma
quantile, false alarm ~10⁻³ per frame), and the strongest tap is always kept. Same channels, old vs new:

| Test | Old estimate | New estimate |
|---|---|---|
| commands at −29 dB | 25 % | **58 %** |
| commands at −28 dB | 58 % | **92 %** |
| `-20 --mono` at −20.5 / −21 dB, complete pictures | 83 % / 25 % | **100 % / 42 %** |
| `0` layered at −1 dB, bytes recovered | 1539 B | **2066 B** |
| `-10 --mono`, HF fading at −9 dB, complete pictures | 5/12 | 4/12 (within noise) |

`PGD_TAPSEL=0` restores the old estimate.

For context, a CCSDS telecommand travels in a CLTU with its own start and tail sequences around BCH or
LDPC codewords, and the CCSDS security layer usually adds a 128-bit MAC. Here the authentication tag is the
error check, and the frame has no headers or sync words at all.

## Tips for a speaker → microphone test

- Phone about 1 m from the computer, lying still, notifications off.
- Medium or even low volume is fine: in our tests a barely audible signal still decoded.
- Start recording a few seconds before playing; the silence is found automatically.

## Home test: a phone plays the probe

`tools/probe_kit.py` turns real space pictures into a "probe pass": the audio a probe would send, one picture per
minute, each with telemetry (picture number, mission time, battery, temperature). With no pictures given it uses
real space pictures that ship with scikit-image (two crops of the Hubble Deep Field, the lunar surface, a NASA
astronaut portrait); any picture works, e.g. public-domain pictures from images.nasa.gov.

```bash
python tools/probe_kit.py kit                       # kit/pass.wav: 4 pictures, about 5 minutes
python pgd/record.py received.wav 330               # laptop = ground station: start recording...
                                                    # ...then play kit/pass.wav on the phone
python pgd/pgd.py scan received.wav kit/got         # every picture and its telemetry
python tools/probe_kit.py --check kit kit/got       # what arrived, compared with what was sent
```

`--target -10` (or `-15`) simulates a farther probe: smaller pictures, but they survive a much quieter or more
distant phone. With `--key key.bin` the telemetry is authenticated and `kit/uplink_cmd.wav` holds a command for the
other direction (laptop speaker → phone recorder → `pgd.py decode --listen --key key.bin`).
Simulated check (phone → air → laptop at −3 dB, 25 Hz offset, 60 ppm clock, 48 kHz recording): 4/4 pictures and
4/4 telemetry lines received with the default `--target 0`.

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
(50 % at −20.75 dB, −21.0 dB with the adaptive channel estimate described under "Telemetry and commands"); `-10 --mono` carries 1666 B (was 1524 B) and decodes 12/12 at −10.5 dB.

Code alone (known channel, `tools/genie.py`): the polar code beats the old turbo code by 0.25 dB on the 133-byte
layer and by 0.1–0.17 dB on 1.5–4.5 kB layers. Version 2 cannot decode version 1 recordings by default:
use `--turbo` for those (and to transmit to a version 1 receiver).

How far from the theoretical limit (`-20 --mono`, 1064 payload bits in 60 s): the Shannon limit is
Eb/N0 = −1.59 dB; the fixed overheads cost 0.76 dB (10 % pilot 0.46, unused prefix 0.17, CRC 0.13), so a perfect
code and receiver would sit near −0.8 dB. Version 2 is at +0.32 dB. For comparison, FT8 decodes 77 bits at
−21 dB in 12.6 s, i.e. Eb/N0 ≈ +5 dB.

## Measured results (honest summary)

- In-band tone (a slowly wobbling whistle at a random frequency in the band), `-10 --mono` at −9 dB, 8 channels:
  without the tone 8/8; tone 10 dB above the signal: 0/8 before, **8/8** with the new notch filter; tone 20 dB
  above the signal: 8/8. The filter looks for narrow lines over the whole recording and in each 0.34 s window,
  and leaves pure noise untouched (`PGD_NOTCH=0` turns it off).
- Mistuned radio: offsets of ±60, ±90 and ±150 Hz, `-10 --mono` at −6 dB, 2 channels each: before, only ±60 Hz
  decoded; now **all**. A pilot-only search over ±400 Hz (about 5 s) recentres the audio when it is sure (pilot
  above 7 sigma) and the offset exceeds 40 Hz (`PGD_WIDE=0` turns it off, `PGD_WIDE=800` widens it).
- Impulsive noise (5 or 20 clicks or static crashes per second, each up to 30 times the noise level, `-10 --mono` at
  −9 dB, 8 channels): 0/8 before, **8/8** (both rates) with the impulse blanker, which zeroes the samples where the in-band
  envelope exceeds 4.5 times its robust RMS (never triggered by Gaussian noise or by clean signals up to 40 dB SNR
  in the tests; `PGD_BLANK=0` turns it off).
- Cheap sound cards and SDRs with a bad clock: sample-rate errors of ±150, ±200 and ±240 ppm, `-10 --mono` at
  −9 dB: before, only up to ±80 ppm was searched and 200 ppm and up failed; now **8/8** at every value
  (`PGD_PPM=240` is the default search range; the sensitivity thresholds above did not move).

- Phone → laptop through the air, profile `0` at very low volume: full image (10 182 / 10 182 bytes),
  about 38 dB PSNR, decoded in ~16 s. At even lower volume profile `0` failed and profile `-10`
  still delivered a recognisable image (27.6 dB) with the signal ~6 dB *below* the noise.
- In simulation (24 test images, paired tests): profile `-20 --mono` decodes 24/24 at −20 dB;
  combining 8 recordings works down to about −27/−28 dB; no false images on pure noise.
- No real radio transmission has been tested yet.

## How it works (short)

Wavelet image coder with embedded bit-planes (telemetry prepended) → polar code with a CRC per layer (list decoding;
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

Commands and messages (`1` = authenticated command, `0` = plain message; add `PGD_LISTEN=1` for a
receiver that looks only for message profiles), and pictures with telemetry:

```bash
python tools/bench_msg.py 1 -27,-28,-29 12
```

```bash
PGD_TLM="T=21.4 V=7.92" python tools/bench.py -10 0 -19,-21 8 photo.png
```

**Tests** (about 10 minutes; the end-to-end ones run the full transmitter, channel and receiver; `-k "not end_to_end and not noise_gives"` runs the fast ones in a second):

```bash
python -m pytest tests
```

## License

MIT — see `LICENSE`.

