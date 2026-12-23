#!/usr/bin/env python3
"""Trilha original (Quirino): violão, piano, cordas e percussão leve, em ré maior.
O último acorde cai na entrada da vinheta (47,7 s). Uso: python3 trilha.py saida.mid"""
import random, sys, mido
random.seed(7)
FIM, COMP = 47.7, 20                  # 20 compassos até a vinheta
BPM = COMP * 4 * 60 / FIM
T = 480; ev = []
def n(c, t, d, nota, v):
    t = max(0, t + random.uniform(-.012, .012)); v = max(1, min(120, int(v + random.uniform(-5, 5))))
    ev.append((t, 1, mido.Message('note_on', channel=c, note=nota, velocity=v)))
    ev.append((t + d, 0, mido.Message('note_off', channel=c, note=nota)))
# canal: (instrumento GM, volume, pan)
for c, (p, vol, pan) in {0: (25, 88, 44), 1: (0, 82, 74), 2: (48, 66, 64), 3: (33, 88, 64), 4: (11, 50, 84)}.items():
    ev += [(0, -1, mido.Message('program_change', channel=c, program=p)),
           (0, -1, mido.Message('control_change', channel=c, control=7, value=vol)),
           (0, -1, mido.Message('control_change', channel=c, control=10, value=pan)),
           (0, -1, mido.Message('control_change', channel=c, control=91, value=55))]
ev.append((0, -1, mido.Message('control_change', channel=9, control=7, value=70)))
AC = {'D': (38, [50, 57, 62, 66, 69]), 'A': (33, [45, 57, 61, 64, 69]), 'Bm': (35, [47, 54, 59, 62, 66]),
      'G': (31, [43, 55, 59, 62, 67]), 'Em': (40, [52, 55, 59, 64, 67])}
PROG = ['D', 'A', 'Bm', 'G'] * 4 + ['D', 'A', 'G', 'A']
MEL = {0: [(0, 78, 1.5), (2, 76, 1), (3, 74, 1)], 1: [(0, 73, 2), (2.5, 69, 1.5)],
       2: [(0, 74, 1.5), (2, 76, 1), (3, 78, 1)], 3: [(0, 71, 3)]}
for b, a in enumerate(PROG):
    t0 = b * 4; bx, no = AC[a]
    # violão dedilhado
    for k, i in enumerate([0, 2, 3, 4, 1, 3, 4, 2]):
        n(0, t0 + k * .5, .9, no[i], 74 if k in (0, 4) else 60)
    # piano: acorde sustentado e melodia esparsa
    for x in no[1:4]: n(1, t0, 3.8, x + 12, 50)
    if b % 8 >= 4 or b >= 16:
        for q, m, d in MEL[b % 4 if b < 16 else [0, 1, 3, 1][b - 16]]: n(1, t0 + q, d, m, 62)
    if b >= 4:   # baixo e percussão entram
        n(3, t0, 1.8, bx, 76); n(3, t0 + 2.5, 1.3, bx, 66)
        for q in (0, 2.5): n(9, t0 + q, .3, 36, 66)
        for q in range(8): n(9, t0 + q * .5, .2, 70, 46 if q % 2 else 34)   # maracas
        if b >= 8:
            for q in (1, 3): n(9, t0 + q, .3, 37, 50)                        # aro
    if b >= 8:   # cordas
        for x in no[2:]: n(2, t0, 4.0, x, 52 + (b - 8) * 1.5)
# acorde final sobre a vinheta
for x in (38, 50, 57, 62, 66, 69): n(0, 80, 5, x, 76)
for x in (50, 62, 66, 69, 74): n(1, 80, 5, x, 66)
for x in (62, 66, 69): n(2, 80, 4, x, 60)
n(3, 80, 5, 38, 78); n(9, 80, 1, 36, 70); n(4, 80, 4, 86, 50); n(4, 80.5, 4, 90, 46)
m = mido.MidiFile(ticks_per_beat=T); tr = mido.MidiTrack(); m.tracks.append(tr)
tr.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM))); ant = 0
for t, _, x in sorted(ev, key=lambda e: (e[0], e[1])):
    k = round(t * T); tr.append(x.copy(time=k - ant)); ant = k
m.save(sys.argv[1])
