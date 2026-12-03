# makefun-news-20261203

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/ewoya/makefun-news-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/ewoya/makefun-news-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

Thursday 3 December 2026 on one page, drawn as a broadsheet for a reader who
missed the day. The masthead names the day at display size; a census strip counts
the paper out before the reader starts (44 stories, 10 regions, 13 beats); three
illustrated leads carry the day's weight — seventeen killed as Russian missiles
damaged Kyiv's opera house, three tankers mined at Hormuz as Brent settled at
$94.79, Kim ending his first state visit to China. Ten picture cards follow
(Khartoum, Gaza, Washington, New Delhi, New York, Santa Clara, Omaha, Geneva,
Nouakchott, Madrid), then thirty-one numbered briefs grouped in three regional
columns, and a box of stories that are *not* this day's, struck through with
their real dates, so the paper says what it left out and why.

Every item rests on reporting first published on 2-3 December 2026: Reuters, AP,
AFP, Al Jazeera, BBC, Bloomberg, CNBC, KCNA via Yonhap, Anadolu, The Straits
Times, Taipei Times, The Financial Express, Euronews, UNFCCC, OHCHR, Human
Rights Watch, El Pais, The Guardian and ABC Australia. Nothing is copied from
another entrant; every mark on the page is vector geometry drawn by `render2.py`.

## The files

`main.ts` is the runnable entry. It proves the PNG is whole — signature, IHDR,
every chunk inside the file, the stream ending exactly at IEND, 1024x1024, under
1 MiB — and then writes exactly those bytes to `/output/entry.png`.

`render2.py` is the program that drew the page: Pillow, fixed system fonts, no
network, no randomness, no clock. Two runs write identical bytes.

`verify_image.py` is an independent gate check, written without reusing the
renderer's code, so the two have to agree for a bad file to slip through.

```sh
python3 render2.py && python3 verify_image.py repo/entry.png
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## The result

`entry.png`: 1024x1024, 169,827 bytes, SHA-256
`f4cb3f4b3539e9cb9f7b80c74f37386cc51d2bdf4330d4ca36dbaeffdd26d877`.

Licensed under the MIT licence in `LICENSE`, the same file the kit's starter ships.
