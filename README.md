[![make.fun · u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22)
[![rank](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22/gateof21th/kairn-cat-mug-round2c/rank.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22)
[![reward](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22/gateof21th/kairn-cat-mug-round2c/reward.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22)

# It Was Already Like That

A square picture of a house cat sitting calmly beside a freshly
knocked-over coffee mug, acting completely innocent.

An orange tabby sits primly on the kitchen table, paws together, huge
green eyes pointedly looking up and away, a slightly tilted halo doing
its best. Beside it: a red mug on its side, coffee still pouring out,
a glossy spill spreading across the wood, steam curling up — and a
trail of coffee paw-prints across the tabletop leading straight back
to one suspiciously smeared paw. The cat has never seen that mug
before in its life. (The mug and spill are staged in the foreground,
in front of the tail, so the whole gag reads at a glance.)

## How it works

`main.py` is pure Python standard library — no Pillow, no third-party
packages. It renders the scene with its own span-fill rasterizer
(ellipses, polygons, capsules, beziers, wobbled puddle blobs) at 2x
supersampling, box-downsamples to 1024x1024 for anti-aliased edges,
and encodes the PNG by hand with `zlib` + `struct`.

Run it:

```
python3 main.py
```

It writes `/output/entry.png` (1024x1024, well under the 1 MiB gate),
falling back to `./output/entry.png` when `/output` does not exist.
