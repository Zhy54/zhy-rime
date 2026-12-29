"""Create both offline files from the English data in a wordfreq 3.1.1 wheel."""
from pathlib import Path
import gzip
import hashlib
import re
import sys
import zipfile

try:
    import msgpack
except ImportError:
    from pip._vendor import msgpack

scheme = Path(__file__).resolve().parents[1] / "scheme"
wheel = Path(sys.argv[1])
if hashlib.sha256(wheel.read_bytes()).hexdigest() != "4b1c6ecffc6198be3396d5cf871c4423ca71c907c231348d352dd54d62b97473":
    raise SystemExit("Expected the wordfreq 3.1.1 wheel. See README.md.")
with zipfile.ZipFile(wheel) as z:
    data = msgpack.unpackb(gzip.decompress(z.read("wordfreq/data/large_en.msgpack.gz")), raw=False)
words = [("a",0), ("i",0)]
for rank, bucket in enumerate(data[1:]):
    for word in bucket:
        if re.fullmatch("[a-z]{2,24}", word):
            words.append((word,rank))
        if len(words) == 60002:
            break
    if len(words) == 60002:
        break
assert len(dict(words)) == 60002
header = """# Adapted from wordfreq 3.1.1 by Robyn Speer. CC BY-SA 4.0.
# https://pypi.org/project/wordfreq/3.1.1/ · https://creativecommons.org/licenses/by-sa/4.0/
# Filtered English words, case variants, prefixes and scaled weights. See DATA.md.
---
name: zhyrime_en
version: "0.1.0-beta.2"
sort: by_weight
use_preset_vocabulary: false
...
"""
counts = {}
with (scheme/"zhyrime_en.dict.yaml").open("w",encoding="utf8",newline="\n") as out:
    out.write(header)
    for word,rank in words:
        for form in (word,word.title()):
            for size in range(1,len(form)+1):
                code = form[:size]
                if size<len(form) and counts.get(code,0)>=18:
                    continue
                counts[code]=counts.get(code,0)+1
                weight=int(10**(9-rank/100)*(20 if size==len(form) else 1))
                out.write(f"{'I' if form=='i' else form}\t{code}\t{min(1000000000,max(1,weight))}\n")
(scheme/"lua"/"zhyrime_words.txt").write_bytes("".join(w+"\n" for w,_ in words).encode("ascii"))
print(len(words), "entries")
