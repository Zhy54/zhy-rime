"""Package only the runtime files and notices. Never traverse the user's Rime directory."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import hashlib

root=Path(__file__).resolve().parents[1]
dist=root/"dist"
dist.mkdir(exist_ok=True)
assets={
    "scheme/zhyrime_en.dict.yaml":"9fe63d807aac98893e3b53556393fcfdac4e97d5c74b7ec98917f74b075beaa5",
    "scheme/lua/zhyrime_words.txt":"6caf7d39fb1303e215789550feffec64059ce1048f21b82cc808ac56c1f374af",
}
names=[
    "README.md","LICENSE","CHANGELOG.md","DATA.md",
    "examples/default.custom.yaml.example","examples/zhyrime.custom.yaml.example",
    "scheme/zhyrime.yaml","scheme/zhyrime_en.schema.yaml",
    "scheme/zhyrime_simp.schema.yaml","scheme/zhyrime_tw.schema.yaml",
    "scheme/lua/zhyrime_input.lua","scheme/lua/zhyrime_learning.lua",
    "scheme/lua/zhyrime_spell.lua",*assets,
]
def digest(data):
    return hashlib.sha256(data).hexdigest()

payload={}
for name in names:
    data=(root/name).read_bytes().replace(b"\r\n",b"\n")
    if name in assets and digest(data)!=assets[name]:
        raise SystemExit("Rebuild data with tools/build_words.py")
    payload[name]=data
archive=dist/"zhy-rime-0.1.0-beta.2.zip"
with ZipFile(archive,"w") as z:
    for name,data in payload.items():
        info=ZipInfo(name)
        info.create_system=3
        info.external_attr=0o100644<<16
        z.writestr(info,data,compress_type=ZIP_DEFLATED,compresslevel=9)
with ZipFile(archive) as z:
    assert z.namelist()==names and z.testzip() is None
    assert all(z.read(n)==payload[n] for n in names)
record=digest(archive.read_bytes())+"  "+archive.name
(dist/"SHA256SUMS.txt").write_bytes((record+"\n").encode("ascii"))
print(record)
