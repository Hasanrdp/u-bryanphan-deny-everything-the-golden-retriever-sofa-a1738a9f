# Deny Everything: The Golden Retriever Sofa Cushion Contest

[![make.fun bounty](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![rank](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/Hasanrdp/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/rank.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![reward](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/Hasanrdp/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/reward.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)

An editorial cartoon of a golden retriever planted proudly in the middle of a
sofa cushion that has well and truly exploded: coral fabric peeled back like a
burst seam, white stuffing everywhere — airborne, on the arms of the sofa, in
drifts on the rug, worn as a hat, one piece stuck to its nose — and the dog
sitting ramrod-straight in the wreckage with half-lidded side-eye, delivering
the only possible verdict: "WASN'T ME."

## How it works

`main.py` is pure Python standard library. It rasterises the cartoon from
vector shapes (ellipses, polygons, capsules) at 2x, box-downsamples to
1024x1024, and writes the PNG bytes directly with `zlib` — no Pillow, no
network, no assets. The output is deterministic: the program pins the expected
byte count and SHA-256 of the finished picture and refuses to write anything
else. The entry image is 60,745 bytes, well under the 1 MiB cap, which also
helps on the smaller-file tie-break.

## Run

```sh
python3 main.py   # writes /output/entry.png
```

Entered in the make.fun bounty
[u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f).
