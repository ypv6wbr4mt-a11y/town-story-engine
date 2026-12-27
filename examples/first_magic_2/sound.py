"""The soundtrack of The First Magic, Part 2, made in code: orchestra, magic, crowds, voices. The instruments and effects
are the ones of part 1 (examples/first_magic/sound.py). -> audio/words.json, audio/final_audio.wav"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); P1 = os.path.join(HERE, "..", "first_magic", "sound.py")
src = open(P1).read()
kit, rest = src.split("# ------------------------------------------------------------------ effects, on the picture\n")
score_defs = rest.split("THEME = [")[0].split("CH = dict(K.CH)")[1]
theme = "THEME = [" + rest.split("THEME = [")[1].split("# 1 wonder")[0]
finish = "import narrate as NA" + rest.split("import narrate as NA")[1]
__file__ = os.path.join(HERE, "sound.py"); exec(compile(kit, P1, "exec"))
voice0 = voice
# ------------------------------------------------------------------ effects, on the picture
def shatter(d=2.2): x = ice(d); t = T(d); return norm(x[:len(t)] + hp(noise(d), 2600) * np.exp(-t * 6) * 1.8)
def growl(d=1.6): t = T(d); f = 46 + 16 * np.sin(np.pi * t / d) + 8 * lp(noise(d), 18) * 20; x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)); return norm((bp(x, 70, 900) + bp(noise(d), 200, 1400) * .5) * np.sin(np.pi * t / d) ** .6)
def suck(d=.6): return whoosh(d, 200, 3000)[::-1] * np.linspace(.2, 1, int(d * SR)) ** 2
S(0, wind(2.8), .16); S(.05, thunder(2.8), .55); S(.1, roar(1.6), .26, -.3); S(0, hum(2.7, 98), .10); [S(.1 + k * .36, flap(), .30, -.3) for k in range(7)]; S(1.7, thunder(2.4), .30, .4)
S(2.7, whoosh(1.0), .3); S(2.75, hum(2.6, 73), .22); S(2.8, shimmer(1.8, "D5"), .13); [S(3.0 + k * .55, zap(.4), .14, (-1) ** k * .4) for k in range(4)]
S(5.3, wind(5.6), .15); S(5.6, thunder(3), .55); S(5.8, boom(), .5); S(5.8, shimmer(1.6, "A4"), .12); S(7.5, thunder(2.4), .36, .4); [S(7.35 + k * .21, zap(.25), .10, (-1) ** k * .5) for k in range(6)]; S(8.2, riser(.9), .30); S(9.1, shatter(2.4), .65); S(9.1, boom(), .85); S(9.1, powerdown(1.5), .22); S(9.4, whoosh(1.6), .3)
S(11.25, boom(1.4), .55); S(11.25, powerdown(.8), .2); [S(11.4 + k * .27, roar(1.1), .30, (-1) ** k * .5) for k in range(5)]; [S(11.5 + k * .14, flap(), .4, (-1) ** k * .3) for k in range(12)]; S(12.4, whoosh(1.1), .45)
[S(13.3 + k * .15, shatter(1.1), .30, (-1) ** k * .5) for k in range(6)]; [S(13.3 + k * .15, boom(.9), .30) for k in range(6)]; S(13.25, crowd(2.4, 1.2), .24); S(13.6, voice("x2"), .16, .4); S(14.2, thunder(2.4), .4)
S(15.4, whoosh(.9), .28); S(15.7, shimmer(1.6, "D5"), .16); S(15.7, hum(2.2, 147), .14); S(15.75, boom(1.4), .3)
S(17.75, hum(2.1, 98), .12); S(18.55, boom(1.4), .45); S(18.6, shimmer(1.2, "D5"), .13); [S(19.85 + k * .333, lib("step_tile_%d" % (k % 5)), .28) for k in range(8)]; [S(19.95 + k * .666, boom(.7), .16) for k in range(4)]
S(22.5, whoosh(.5), .4); S(22.82, boom(), .95); S(22.82, lib("ac_stone_door_0"), .4); S(22.9, wind(2.4), .12); [S(23.2 + k * .333, lib("step_tile_%d" % (k % 5)), .28) for k in range(5)]; S(24.6, hum(4.8, 147), .06)
S(29.3, whoosh(.7), .3); S(29.6, shatter(1.2), .22); [S(29.75 + i * .11, K.bell(hz(n), .8, 1.8), .16, (-1) ** i * .5) for i, n in enumerate(["D5", "F5", "A5", "C5", "E5", "G5", "D5"])]; S(29.75, boom(1.4), .5); S(29.8, hum(3.0, 110), .12)
S(32.6, whoosh(1.7, 160, 2200), .34); S(32.7, wind(8), .06); S(35.8, shimmer(1.4, "A4"), .12); S(38.3, riser(1.3), .24); S(39.6, boom(), .7); S(39.6, shimmer(1.4, "D5"), .16)
[S(40.7 + i * .12, whoosh(.45, 300 + i * 120, 2600 + i * 300), .24, (-1) ** i * .5) for i in range(7)]; S(40.8, fire(1.4), .10, -.4); S(40.9, hum(6.7, 110), .08); S(46.7, riser(.85), .32); S(47.45, suck(.45), .5); S(47.8, boom(), .85); S(47.8, powerdown(1.2), .24); [S(49.1 + k * .22, lib("step_tile_%d" % k), .26) for k in range(3)]
S(51.1, boom(1.4), .4); S(51.1, hum(1.8, 73), .2); S(52.7, whoosh(2.4, 90, 900), .5); S(52.9, wind(2.6), .2); S(53.3, thunder(2.6), .4); [S(53.0 + k * .5, growl(1.1), .22, (-1) ** k * .5) for k in range(5)]
S(55.4, wind(2.7), .10); S(56.35, boom(1.8), .55); S(56.3, hum(1.8, 55), .22)
S(58.28, shatter(2.4), .95); S(58.28, boom(), .9); S(58.3, thunder(2.0), .4); S(58.4, voice("x2"), .42, .4); S(58.7, voice("x3"), .38, -.4); S(58.4, crowd(1.6, 1.5), .22)
S(59.75, thunder(3.0), .6); S(59.8, hum(1.8, 55), .24); S(60.65, riser(.75), .34); [S(61.35 + i * .13, whoosh(.7, 120, 1600), .34, (-1) ** i * .6) for i in range(8)]; S(61.4, boom(), .85); [S(61.7 + k * .33, growl(1.2), .30, (-1) ** k * .6) for k in range(11)]; S(61.6, crowd(4.0, 1.5), .30); S(61.9, voice("x1"), .44, -.4); S(63.2, voice("x2"), .44, .4); S(63.8, voice("x3"), .42, -.2); [S(61.6 + k * .1, lib("step_concrete_%d" % (k % 5)), .13, (-1) ** k * .4) for k in range(39)]
S(65.65, boom(), .7); S(65.7, shimmer(1.4, "D5"), .16); S(65.7, hum(1.9, 147), .16)
S(67.6, thunder(2.6), .5); S(67.6, hum(4.2, 55), .16); S(69.4, boom(), .6); S(70.1, boom(1.4), .55); S(71.7, riser(.45), .3); S(72.1, boom(), 1.0); S(72.15, thunder(3.0), .7); S(72.2, lp(noise(2.3), 100) * 7, .4); S(72.3, whoosh(2.0, 120, 1500), .45)
S(74.5, riser(.45), .3); S(74.95, boom(), .9); S(75.0, roar(2.0), .75); S(75.0, shimmer(1.8, "D5"), .18); [S(75.2 + k * .4, flap(), .45) for k in range(8)]; S(76.65, boom(), .9); S(76.7, growl(1.9), .95); S(76.6, thunder(2.4), .4)
S(78.3, roar(1.1), .7, -.4); S(78.5, growl(1.0), .7, .4); [(S(t, boom(), g), S(t, thunder(2.2), g * .6), S(t + .05, zap(.5), .25, .3)) for t, g in ((79.15, 1.1), (79.55, .6), (80.5, 1.0), (80.95, .6), (81.45, .6), (82.0, 1.0))]; S(79.7, roar(1.5), .7, -.4); S(80.9, growl(1.3), .8, .4); S(81.5, roar(1.2), .7, -.3); S(80.2, whoosh(1.6), .4); [S(78.4 + k * .38, flap(), .4, -.3) for k in range(11)]
S(82.7, crowd(3.0, .5), .06); [S(83.0 + k * .62, heart(), .5) for k in range(5)]; S(84.0, growl(1.9), .75); S(85.2, whoosh(.8, 150, 1800), .5); S(86.03, boom(), .8); S(86.05, suck(.3), .3); S(86.1, hum(3.2, 55), .20); S(89.0, suck(.35), .5); S(89.35, boom(), 1.0); S(89.36, shimmer(1.4, "D4", 0), .18); S(89.4, powerdown(1.6), .3)
S(90.4, wind(1.8), .12); S(92.3, wind(13), .09); S(93.5, whoosh(2.4, 80, 700), .28); S(95.9, boom(1.4), .32); [S(98.9 + k * .8, heart(), .42) for k in range(8)]; S(101.0, thunder(2.8), .16)
S(105.35, boom(), 1.1); S(105.4, thunder(3.4), .75); S(105.4, whoosh(2.4, 90, 1200), .55); S(105.5, hum(5.7, 55), .30); S(105.6, lp(noise(5.4), 90) * 7, .35); [S(105.8 + k * .55, zap(.5), .20, (-1) ** k * .5) for k in range(9)]; S(107.4, growl(2.4), .5); S(109.2, boom(1.8), .7); S(109.9, riser(1.3), .4)

# ------------------------------------------------------------------ the score: the same theme as part 1, now under attack
exec("CH = dict(K.CH)" + score_defs + theme)
m.add(0, K.cymbal(2.4, .3, False)); drums([0, .5], 1.3, 42); q = block(0, 5.35, ["Dm", "Bb", "Gm", "A"], .9, 1.0, .7, .9, .6, 6, .7, 2); th(.0, q / 4, .7, n=7)
q = block(5.35, 9.1, ["Gm", "Edim", "A"], .8, 1.0, .5, .9, .7, 8, .9, 2); m.add(8.0, K.cymbal(1.1, .3)); drums([9.1, 9.5], 1.5, 40); m.add(9.1, K.cymbal(2.4, .32, False)); q = block(9.1, 15.5, ["Dm", "Bb", "Gm", "A"], .95, 1.0, .9, .9, .5, 8, .95, 4); th(9.1, q / 4, .8, n=9)
chord(15.5, 2.3, "Bb", .6, .2, .7); bells(15.7, ["D5", "F5", "Bb4", "D5", "F5", "D5"], .34, .12)
chord(17.75, 2.1, "Gm", .5, .2, .5); q = block(19.85, 22.8, ["Dm", "A"], .6, .9, .4, .8, .3, 8, .8, 4); drums([22.82, 23.3], 1.5, 40); m.add(22.82, K.cymbal(2.2, .3, False)); chord(22.82, 1.9, "D", 1.0, 1.0, .8); block(24.7, 29.4, ["Gm", "Edim"], .34, .4, 0, 0, .3); bells(27.3, ["D5", "A4", "Bb4", "F5"], .5, .08); chord(29.6, 3.1, "Dm", .75, .5, .8); drums([29.75], 1.2, 42)
q = block(32.7, 38.3, ["F", "C", "Dm", "Bb"], .6, .75, .2, .4, .6, 6, .5, 1); th(32.8, q / 4, .5, K.strings); chord(38.3, 1.3, "A", .7, .5, .6); m.add(38.6, K.cymbal(1.0, .28)); chord(39.6, 1.2, "D", 1.0, .9, 1.0); drums([39.6], 1.3, 42)
q = block(40.8, 46.7, ["Dm", "F", "Gm", "Bb"], .5, .65, .1, .3, .4, 6, .55, 1); ost(46.7, 47.7, ["A"], 1, .125, .8); drums([47.8], 1.4, 40); chord(47.8, 1.6, "Edim", .55, .3, .6)
block(51.0, 55.4, ["Dm", "Edim"], .55, .9, .2, .8, .4, 8, .9, 4); chord(55.45, 2.6, "Cm", .6, .5, .7); drums([56.35], 1.3, 38); m.add(57.3, K.cymbal(.95, .3))
m.add(58.28, K.cymbal(2.2, .32, False)); q = block(58.28, 65.5, ["Dm", "Cm", "Gm", "Bb", "Edim", "A"], 1.0, 1.05, .9, 1.1, .7, 8, 1.0, 4); chord(65.65, 1.9, "D", 1.0, 1.0, .9); drums([65.65, 66.6], 1.4, 42)
q = block(67.6, 72.1, ["Cm", "Dm", "Edim"], .75, .95, .7, .9, .8, 8, .7, 2); tune(67.7, [("D4", 1.1), ("Eb4", 1.1), ("C4", 1.3)], .5); drums([72.1, 72.6, 73.3], 1.5, 38); m.add(72.1, K.cymbal(2.4, .34, False)); block(72.1, 74.5, ["Cm", "A"], 1.05, 1.1, 1.0, 1.1, 1.0, 8, .9)
# the duel: the theme at its biggest
m.add(74.95, K.cymbal(2.4, .32, False)); q = block(74.95, 82.7, ["Dm", "Bb", "F", "C", "Gm", "Bb", "Dm", "A"], 1.05, 1.2, 1.0, 1.2, 1.0, 8, 1.1, 4); th(74.95, q / 2.2, 1.0); drums(np.arange(79.15, 82.6, q / 4), .7, 62); [m.add(t, K.cymbal(1.6, .28, False)) for t in (79.15, 80.5, 82.0)]
ost(82.8, 86.0, ["Edim", "A"], 1.6, .16, .75); chord(82.8, 3.2, "Edim", .4, .1); drums([84.4, 85.2, 85.6], 1.0, 46); drums([86.03], 1.5, 38); chord(86.05, 3.2, "Dm", .34, 0, .7); m.add(88.4, K.cymbal(.95, .28)); drums([89.35], 1.6, 38); chord(89.4, 2.0, "D", .5, 0, .8)
block(91.5, 96.3, ["Bb", "Gm"], .42, .5, .1, .2, .4); chord(96.3, 4.6, "Cm", .45, .3, .5); tune(96.6, [("D4", 1.3), ("Eb4", 1.3), ("C4", 1.6)], .3, K.strings); chord(101.0, 4.2, "Edim", .45, .2, .5); drums([101.0], .9, 40); bells(103.4, ["D5", "A4", "Bb4", "C#5"], .42, .10); m.add(104.4, K.cymbal(.95, .3))
drums([105.35, 105.8, 106.6], 1.6, 38); m.add(105.35, K.cymbal(2.6, .34, False)); q = block(105.35, BLACK, ["Dm", "Bb", "Gm", "Edim", "A"], 1.1, 1.25, 1.1, 1.3, 1.1, 8, 1.0, 4); m.add(BLACK - 1.6, K.cymbal(1.55, .34))
b = K.reverb(m.b, 2.4, .32); i = int(BLACK * SR); k = int(.06 * SR); b[i - k:i] *= np.linspace(1, 0, k)[:, None]; b[i:] = 0
e = K.Mix(END); [(e.add(BLACK + .3, K.strings(hz(x), 1.4, .16, .02)), e.add(BLACK + .3, K.brass(hz(x), 1.0, .22, .02), .2)) for x in CH["Dm"][:5]]; e.add(BLACK + .3, K.drum(40, 1.4, 1.6)); b += K.reverb(e.b, 2.0, .35)[:len(b)]; MUS = b[:N]
fx = K.reverb(SFX.b, 1.6, .15); i = int(BLACK * SR); fx[i:] *= np.exp(-np.arange(len(fx) - i) / SR * 14)[:, None]; SFX = fx[:N]
# ------------------------------------------------------------------ voices + caption times + mix (as in part 1)
finish = finish.replace('("n1a", "c2a", "c2b", "c2c", "c5a", "c5b")', '("n1a", "n1b", "n1c", "o4", "n4a", "n5a", "n5b", "n6c")').replace('{"crystal": 1.15, "book": 1.15, "ancient": 1.1}', '{"mordren": 1.12, "kael": 1.1}')
exec(compile(finish, __file__, "exec"))
