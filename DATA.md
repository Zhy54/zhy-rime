# English data and attribution

`scheme/zhyrime_en.dict.yaml` and `scheme/lua/zhyrime_words.txt` in the release archive are derived from [wordfreq 3.1.1](https://pypi.org/project/wordfreq/3.1.1/#license) by Robyn Speer. These two data files are distributed under [Creative Commons Attribution-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-sa/4.0/). The Unlicense in LICENSE applies to original project code and configuration only.

## Changes

Zhy54 selected 60,000 alphabetic English entries of 2–24 letters in frequency order and added a and i. The Rime table contains prefixes, case variants and scaled weights. The spelling index contains lower-case words in frequency order. No personal usage data is included. The build procedure is in [tools/build_words.py](tools/build_words.py).

## Upstream sources

The [wordfreq data notices and bibliography](https://pypi.org/project/wordfreq/3.1.1/#license) document the contributing corpora. Credits include the following sources.

- [SUBTLEX](https://crr.ugent.be/programs-data/subtitle-frequencies) is freely available data from Marc Brysbaert and colleagues. English sources include SUBTLEX-US by Marc Brysbaert and Boris New, and SUBTLEX-UK by Walter J. B. van Heuven, Pawel Mandera, Emmanuel Keuleers and Marc Brysbaert. The upstream project also credits the SUBTLEX-CH, SUBTLEX-DE and SUBTLEX-NL teams.
- [OpenSubtitles](https://www.opensubtitles.org/) via [OPUS OpenSubtitles 2018](https://opus.nlpl.eu/OpenSubtitles.php).
- [Google Books Ngram Viewer](https://books.google.com/ngrams) and [Google Books Syntactic Ngrams](https://commondatastorage.googleapis.com/books/syntactic-ngrams/index.html).
- [Leeds Internet Corpus](http://corpus.leeds.ac.uk/list.html), University of Leeds Centre for Translation Studies, [Wikipedia contributors](https://www.wikipedia.org/) and [ParaCrawl](https://paracrawl.eu/).
- The upstream distribution also uses aggregated Twitter word frequencies.

## Runtime dependencies

The schemas reference [Rime](https://github.com/rime/librime), [librime-lua](https://github.com/hchunhui/librime-lua), [Luna Pinyin](https://github.com/rime/rime-luna-pinyin), [Stroke](https://github.com/rime/rime-stroke) and [OpenCC](https://github.com/BYVoid/OpenCC) supplied by the host installation. Their files are not redistributed here.
