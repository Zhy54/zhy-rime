import ctypes as c
import os
from pathlib import Path

root = Path(os.environ.get("WEASEL_DIR","C:/Program Files/Rime/weasel-0.18.0"))
ids = ["zhyrime_simp", "zhyrime_tw"]
I, P, V = c.c_int, c.c_char_p, c.c_void_p


class Traits(c.Structure):
    _fields_ = [("size", I), ("shared", P), ("user", P), ("dist", P), ("code", P),
                ("version", P), ("app", P), ("modules", V), ("level", I), ("log", P)]


class Commit(c.Structure):
    _fields_ = [("size", I), ("text", P)]


class Candidate(c.Structure):
    _fields_ = [("text", P), ("comment", P), ("reserved", V)]


class Context(c.Structure):
    _fields_ = [("size", I), ("length", I), ("cursor", I), ("start", I), ("end", I),
                ("preedit", P), ("per_page", I), ("page", I), ("last", I),
                ("highlight", I), ("count", I), ("items", c.POINTER(Candidate)),
                ("keys", P), ("preview", P), ("padding", c.c_byte * 256)]


def read_session():
    cm = Commit(c.sizeof(Commit) - 4)
    committed = ""
    if d.RimeGetCommit(s, c.byref(cm)):
        committed = cm.text.decode()
        d.RimeFreeCommit(c.byref(cm))
    ctx = Context(c.sizeof(Context) - 4)
    assert d.RimeGetContext(s, c.byref(ctx))
    pre = (ctx.preedit or b"").decode()
    preview = (ctx.preview or b"").decode()
    menu = [ctx.items[i].text.decode() for i in range(ctx.count)]
    highlight = ctx.highlight + 1 if menu else 0
    d.RimeFreeContext(c.byref(ctx))
    return committed, pre, preview, highlight, menu
