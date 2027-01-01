"""Un maillage tel que le programme le lit."""
import struct
import numpy as np
from kit import STOREYS


def encode(a, lod, sort, style):
    """One mesh as the program reads it: y up, in a box one wide and one high, 14 bytes a corner. The
    style goes over the level: a reader that does not know it finds no such level."""
    w, t = sort["large"], sort["haut"]
    p, n = a["p"][:, [0, 2, 1]] * (1, 1, -1) / (w, t, w), a["n"][:, [0, 2, 1]] * (1, 1, -1)
    up = np.where(np.isin(a["mat"], list(STOREYS)), t, w)
    uv = np.column_stack([a["uv"][:, 0] / w, a["uv"][:, 1] / up])
    lo, span = uv.min(0), np.maximum(uv.max(0) - uv.min(0), 1e-6)
    # x, z: 65536 to the width; y: 40960 to the height, 1 and 0 exactly.
    q = np.column_stack([p[:, 0] * 65536 + 32768, p[:, 1] * 40960 + 16384, p[:, 2] * 65536 + 32768])
    n = n / np.abs(n).sum(1, keepdims=True)
    s = np.where(n[:, :2] >= 0, 1.0, -1.0)
    oct_ = np.where(n[:, 2:] < 0, (1 - np.abs(n[:, 1::-1])) * s, n[:, :2])
    rows = np.zeros(len(p), np.dtype([("p", "<u2", 3), ("uv", "<u2", 2), ("n", "i1", 2), ("m", "u1"), ("l", "u1")]))
    rows["p"] = np.clip(np.round(q), 0, 65535)
    rows["uv"] = np.round((uv - lo) / span * 65535)
    rows["n"] = np.round(oct_ * 127)
    rows["m"], rows["l"] = a["mat"], np.round(a["ao"] * 255)
    # (Light a shade apart is one corner.)
    rows["l"] = rows["l"] // 3 * 3
    seen, index = np.unique(rows, return_inverse=True)
    index = index.ravel().reshape(-1, 3)
    index = index[(index[:, 0] != index[:, 1]) & (index[:, 1] != index[:, 2]) & (index[:, 0] != index[:, 2])]
    head = struct.pack("<IIIIffff", sort["numero"], lod | style << 8, len(seen), index.size, *lo, *span)
    body = seen.tobytes() + index.astype("<u2" if len(seen) < 65536 else "<u4").tobytes()
    return head + body + b"\0" * (-len(body) % 4), len(seen), len(index)
