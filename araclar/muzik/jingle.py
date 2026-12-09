#!/usr/bin/env python3
"""Surge XT ile üç stem'li kısa marka jingle üretir."""
import argparse
import math
from pathlib import Path
import sys

import mido
import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy.signal import resample_poly
from pedalboard import load_plugin, Limiter

SR = 48000
ROOTS = {"C": 0, "C#": 1, "DB": 1, "D": 2, "D#": 3, "EB": 3, "E": 4,
         "F": 5, "F#": 6, "GB": 6, "G": 7, "G#": 8, "AB": 8,
         "A": 9, "A#": 10, "BB": 10, "B": 11}
PLUGIN = [Path('/Library/Audio/Plug-Ins/VST3/Surge XT.vst3'),
          Path.home() / 'Library/Audio/Plug-Ins/VST3/Surge XT.vst3']
FACTORY = Path('/Library/Application Support/Surge XT/patches_factory')


def notes(character, root, duration, tempo):
    beat = 60 / tempo
    scale = [0, 2, 4, 7, 9] if character != 'kurumsal' else [0, 2, 4, 5, 7]
    pattern = {'sicak': [0, 2, 4, 2, 1, 0], 'enerjik': [0, 2, 4, 3, 4, 2, 0, 0],
               'kurumsal': [0, 2, 3, 4, 2, 0]}[character]
    melody = []
    usable = max(.7, duration - .55)
    step = min(beat * (.55 if character == 'enerjik' else .78), usable / len(pattern))
    for i, degree in enumerate(pattern):
        start = .08 + i * step
        melody.append((start, min(start + step * .82, duration - .18), 60 + root + scale[degree], 90))
    harmony = [0, 4, 7] if character != 'kurumsal' else [0, 4, 7, 11]
    chords = [(0.05, duration - .35, 48 + root + x, 54) for x in harmony]
    bass = [(0.05, min(duration - .3, beat * 1.7), 36 + root, 75)]
    if duration > 2.6:
        bass.append((duration * .55, duration - .28, 36 + root + 7, 69))
    return {'melodi': melody, 'akor': chords, 'bas': bass}


def midi_file(path, parts, tempo):
    mid = mido.MidiFile(ticks_per_beat=480)
    for name, events in parts.items():
        track = mido.MidiTrack(); mid.tracks.append(track)
        track.append(mido.MetaMessage('track_name', name=name, time=0))
        track.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(tempo), time=0))
        timed = []
        for start, end, note, velocity in events:
            timed += [(int(start * tempo / 60 * 480), True, note, velocity),
                      (int(end * tempo / 60 * 480), False, note, 0)]
        previous = 0
        for tick, on, note, velocity in sorted(timed):
            track.append(mido.Message('note_on' if on else 'note_off', note=note,
                                      velocity=velocity, time=tick - previous))
            previous = tick
    mid.save(path)


def set_sound(plugin, part, character):
    choices = {'melodi': ('Leads', 'Square.fxp'), 'akor': ('Pads', 'Warmth.fxp'),
               'bas': ('Basses', 'Sub 1.fxp')}
    folder, filename = choices[part]
    preset = FACTORY / folder / filename
    if preset.exists():
        try:
            plugin.load_preset(str(preset))
            print(f'{part}: fabrika preseti {preset.name}')
            return
        except Exception as exc:
            print(f'{part}: .fxp preset yüklenemedi ({type(exc).__name__}); parametre sesi')
    else:
        print(f'{part}: uygun fabrika preseti bulunamadı; parametre sesi')
    settings = {
        'melodi': (.003, .14, 12., .16),
        'akor': (.18 if character == 'sicak' else .055, .55, 67., .38),
        'bas': (.005, .18, 43., .12),
    }
    attack, decay, sustain, release = settings[part]
    for key, value in [('a_amp_eg_attack', attack), ('a_amp_eg_decay', decay),
                       ('a_amp_eg_sustain', sustain), ('a_amp_eg_release', release)]:
        try:
            getattr(plugin, key).raw_value = value
        except Exception:
            try: setattr(plugin, key, value)
            except Exception as exc: print(f'Uyarı: {key} ayarlanamadı: {exc}', file=sys.stderr)


def true_peak(audio):
    return float(np.max(np.abs(resample_poly(audio, 4, 1, axis=0))))


def metrics(audio):
    peak = true_peak(audio)
    loud = pyln.Meter(SR).integrated_loudness(audio)
    return 20 * math.log10(max(peak, 1e-12)), loud


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--tempo', type=int, default=110)
    parser.add_argument('--ton', default='C')
    parser.add_argument('--sure', type=float, default=5)
    parser.add_argument('--karakter', choices=['sicak', 'enerjik', 'kurumsal'], default='sicak')
    args = parser.parse_args()
    if not 40 <= args.tempo <= 240 or not 2 <= args.sure <= 30:
        parser.error('tempo 40–240, süre 2–30 saniye olmalı')
    root = ROOTS.get(args.ton.upper())
    if root is None: parser.error('ton C, C#, Db ... B olmalı')
    plugin_path = next((x for x in PLUGIN if x.exists()), None)
    if plugin_path is None: parser.error('Surge XT.vst3 bulunamadı')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    parts = notes(args.karakter, root, args.sure, args.tempo)
    midi_file(args.output.with_suffix('.mid'), parts, args.tempo)
    stems = {}
    for part, events in parts.items():
        plugin = load_plugin(str(plugin_path))
        set_sound(plugin, part, args.karakter)
        messages = []
        for start, end, note, velocity in events:
            messages += [(mido.Message('note_on', note=note, velocity=velocity).bytes(), start),
                         (mido.Message('note_off', note=note).bytes(), end)]
        audio = plugin(messages, duration=args.sure, sample_rate=SR, num_channels=2)
        audio = np.asarray(audio, dtype=np.float64)
        if audio.shape[0] == 2: audio = audio.T
        if audio.shape != (round(args.sure * SR), 2) or not np.isfinite(audio).all() or np.max(np.abs(audio)) < 1e-5:
            raise RuntimeError(f'{part}: sessiz veya bozuk Surge XT çıktısı: {audio.shape}')
        stems[part] = audio
        sf.write(args.output.with_name(args.output.stem + '_' + part + '.wav'), audio, SR, subtype='PCM_24')
    mix = sum(stems[p] * gain for p, gain in [('melodi', .52), ('akor', .26), ('bas', .22)])
    meter = pyln.Meter(SR)
    loud = meter.integrated_loudness(mix)
    if not np.isfinite(loud): raise RuntimeError('Miks LUFS ölçümü başarısız')
    mix = pyln.normalize.loudness(mix, loud, -14)
    limiter = Limiter(threshold_db=-1.3, release_ms=80)
    mix = np.asarray(limiter(mix.T.astype(np.float32), SR), dtype=np.float64).T
    limited_loudness = meter.integrated_loudness(mix)
    if np.isfinite(limited_loudness):
        mix = pyln.normalize.loudness(mix, limited_loudness, -14)
    # 4x örneklemeli tepe ölçümü, son aşamada -1 dBTP tavanını korur.
    peak = true_peak(mix)
    if peak > 10 ** (-1 / 20): mix *= 10 ** (-1 / 20) / peak
    if not np.isfinite(mix).all() or np.max(np.abs(mix)) < 1e-5:
        raise RuntimeError('Son miks sessiz veya bozuk')
    sf.write(args.output, mix, SR, subtype='PCM_24')
    written, rate = sf.read(args.output)
    peak_db, lufs = metrics(written)
    print(f'{args.output}: {len(written)/rate:.3f} s, {peak_db:.2f} dBTP, {lufs:.2f} LUFS, 48 kHz / 24 bit')
    if peak_db > -0.95: raise RuntimeError('True peak sınırı aşıldı')


if __name__ == '__main__': main()
