"""Turn an IEEE-style numbered reference list into a LaTeX thebibliography
(refs.tex) with keys b1, b2, ... so the body can use \\cite{bN}.

Usage:
  python -I -X utf8 extract_refs.py paper.pdf FIRST_PAGE LAST_PAGE OUT.tex
         [--start References] [--stop "Firstname Lastname received"]

Why position-based: in plain text dumps the "[N]" label often comes AFTER its
entry, and entries that wrap across a column or page break get split. Here
each text line is assigned to the nearest label at or above it in the same
column; lines above the first label of a column continue the previous entry.
"""
import argparse
import json
import re

import fitz

KEEP_HYPHEN = {
    "multi", "co", "non", "self", "many", "two", "agent", "swarm", "large", "real",
    "data", "privacy", "energy", "time", "cloud", "edge", "game", "consensus",
    "sample", "bio", "cross", "pigeon", "next", "human", "sub", "semi", "hyper",
    "fault", "population", "dimension", "fine", "coarse", "task", "short", "long",
    "event", "quasi", "anti", "post", "inter", "intra", "demand", "power", "market",
    "high", "low", "user", "peer", "state", "network", "model", "problem",
}


def join_lines(t):
    def j(m):
        left, right = m.group(1), m.group(2)
        if left.lower() in KEEP_HYPHEN or not right[:1].islower():
            return left + "-" + right
        return left + right
    t = t.replace(" ", " ")
    t = re.sub(r"(\w+)-\n(\w+)", j, t)
    t = re.sub(r"\s*\n\s*", " ", t)
    return re.sub(r"\s{2,}", " ", t).strip()


def tex_escape(t):
    t = t.replace("\\", r"\textbackslash{}")
    for a, b in [("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_"),
                 ("$", r"\$"), ("~", r"\textasciitilde{}")]:
        t = t.replace(a, b)
    t = t.replace("−", "--").replace("–", "--")
    return t.replace("“", "``").replace("”", "''")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("first", type=int)
    ap.add_argument("last", type=int)
    ap.add_argument("out")
    ap.add_argument("--start", default="References")
    ap.add_argument("--stop", default=None,
                    help="text that marks the end, e.g. the first author bio")
    ap.add_argument("--mid", type=float, default=None,
                    help="x coordinate splitting the two columns (default page width/2)")
    a = ap.parse_args()
    d = fitz.open(a.pdf)
    label_re = re.compile(r"\s*\[(\d+)\]\s*")
    entries, cur, started, done = {}, None, False, False
    for pn in range(a.first - 1, a.last):
        pg = d[pn]
        mid = a.mid or pg.rect.width / 2
        lines = []
        for b in pg.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                t = "".join(s["text"] for s in l["spans"])
                x0, y0 = l["bbox"][0], l["bbox"][1]
                if y0 < 45 or y0 > pg.rect.height - 40:  # running head / foot
                    continue
                lines.append((0 if x0 < mid else 1, y0, x0, t))
        for c in (0, 1):
            L = sorted([l for l in lines if l[0] == c], key=lambda r: (round(r[1]), r[2]))
            labels = [(l[1], int(label_re.fullmatch(l[3]).group(1)))
                      for l in L if label_re.fullmatch(l[3])]
            for _, y, x, t in L:
                s = t.strip()
                if not started:
                    if s.startswith(a.start):
                        started = True
                    continue
                if a.stop and a.stop in s:
                    done = True
                    break
                if label_re.fullmatch(s):
                    continue
                lab = [k for ly, k in labels if ly <= y + 3]
                k = lab[-1] if lab else cur
                if k is None:
                    continue
                cur = k
                entries.setdefault(k, []).append(t.strip())
            if done:
                break
        if done:
            break
    n = max(entries) if entries else 0
    missing = [k for k in range(1, n + 1) if k not in entries]
    out = [r"\begin{thebibliography}{%d}" % n]
    for k in sorted(entries):
        out.append(r"\bibitem{b%d} " % k + tex_escape(join_lines("\n".join(entries[k]))))
    out.append(r"\end{thebibliography}")
    open(a.out, "w", encoding="utf-8").write("\n\n".join(out) + "\n")
    json.dump(entries, open(a.out + ".raw.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=0)
    print(f"{len(entries)} entries, max={n}, missing={missing}")


if __name__ == "__main__":
    main()
