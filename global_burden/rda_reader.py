"""Minimal reader for R .rda files (XDR serialization), enough for data.frames."""
import bz2, gzip, lzma, struct, sys
import numpy as np


class R:
    def __init__(self, buf):
        self.b, self.p, self.refs = buf, 0, []

    def i(self):
        v = struct.unpack_from(">i", self.b, self.p)[0]; self.p += 4; return v

    def ints(self, n):
        a = np.frombuffer(self.b, ">i4", n, self.p); self.p += 4 * n; return a

    def dbls(self, n):
        a = np.frombuffer(self.b, ">f8", n, self.p); self.p += 8 * n; return a

    def length(self):
        n = self.i()
        if n == -1:
            hi, lo = self.i(), self.i(); n = (hi << 32) + lo
        return n

    def strvec(self):
        self.i(); n = self.i()
        return [self.item() for _ in range(n)]

    def attrs(self, has):
        return self.item() if has else None

    def item(self):
        f = self.i(); t = f & 0xFF; has_attr = f & (1 << 9); has_tag = f & (1 << 10)
        if t == 254: return None
        if t in (253, 252, 251, 250, 242, 241): return ("special", t)
        if t == 255:
            idx = f >> 8
            if idx == 0: idx = self.i()
            return self.refs[idx - 1]
        if t in (249, 248, 247):
            v = ("ns", self.strvec()); self.refs.append(v); return v
        if t == 1:
            v = ("sym", self.item()); self.refs.append(v); return v
        if t == 4:
            env = {"type": "env"}; self.refs.append(env)
            self.i(); env["enclos"] = self.item(); env["frame"] = self.item()
            env["hash"] = self.item(); env["attr"] = self.item(); return env
        if t in (2, 3, 5, 6, 17, 239, 240):
            a = self.item() if has_attr else None
            tag = self.item() if has_tag else None
            car = self.item(); cdr = self.item()
            return {"type": "pairlist", "tag": tag, "car": car, "cdr": cdr, "attr": a}
        if t == 22:
            v = {"type": "extptr"}; self.refs.append(v)
            self.item(); self.item(); v["attr"] = self.attrs(has_attr); return v
        if t == 23:
            v = {"type": "weakref"}; self.refs.append(v); v["attr"] = self.attrs(has_attr); return v
        if t == 9:
            n = self.i()
            if n == -1: return None
            s = self.b[self.p:self.p + n].decode("utf-8", "replace"); self.p += n; return s
        if t in (10, 13):
            n = self.length(); v = self.ints(n).astype(np.int64)
            return {"type": "vec", "v": v, "attr": self.attrs(has_attr)}
        if t == 14:
            n = self.length(); v = self.dbls(n)
            return {"type": "vec", "v": v, "attr": self.attrs(has_attr)}
        if t == 15:
            n = self.length(); v = self.dbls(2 * n)
            return {"type": "vec", "v": v, "attr": self.attrs(has_attr)}
        if t == 16:
            n = self.length(); v = [self.item() for _ in range(n)]
            return {"type": "vec", "v": v, "attr": self.attrs(has_attr)}
        if t in (19, 20):
            n = self.length(); v = [self.item() for _ in range(n)]
            return {"type": "list", "v": v, "attr": self.attrs(has_attr)}
        if t == 238:
            info = self.item(); state = self.item(); attr = self.item()
            cls = info["car"][1] if isinstance(info, dict) else None
            if cls == "compact_intseq" or cls == "compact_realseq":
                n, start, step = state["v"][:3]
                return {"type": "vec", "v": start + step * np.arange(int(n)), "attr": attr}
            if cls and cls.startswith("wrap_"):
                inner = state["v"][0]; return inner
            if cls == "deferred_string":
                base = state["car"]
                return {"type": "vec", "v": [str(x) for x in base["v"]], "attr": attr}
            return state
        raise ValueError(f"unhandled SEXP type {t} at {self.p}")


def pl_to_dict(pl):
    out = {}
    while isinstance(pl, dict) and pl.get("type") == "pairlist":
        out[pl["tag"][1]] = pl["car"]; pl = pl["cdr"]
    return out


def load(path):
    raw = open(path, "rb").read()
    if raw[:2] == b"\x1f\x8b": raw = gzip.decompress(raw)
    elif raw[:3] == b"BZh": raw = bz2.decompress(raw)
    elif raw[:6] == b"\xfd7zXZ\x00": raw = lzma.decompress(raw)
    assert raw[:5] in (b"RDX2\n", b"RDX3\n"), raw[:5]
    r = R(raw); r.p = 7
    ver = r.i(); r.i(); r.i()
    if ver == 3:
        n = r.i(); r.p += n
    top = pl_to_dict(r.item())
    res = {}
    for name, obj in top.items():
        attr = pl_to_dict(obj["attr"])
        cols = attr["names"]["v"]
        data = {}
        for c, col in zip(cols, obj["v"]):
            v = col["v"]
            ca = pl_to_dict(col["attr"]) if col.get("attr") else {}
            if "levels" in ca:
                lv = ca["levels"]["v"]; v = [lv[k - 1] if k > 0 else None for k in v]
            data[c] = v
        res[name] = data
    return res
