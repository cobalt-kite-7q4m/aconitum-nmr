"""Draw a staged connectivity scheme and paired native NOESY windows."""

import argparse
import ast
import json
import sys
from pathlib import Path


def read_coordinates(data):
    source = (data / "draw_chemical_schemes_v021i.py").read_text(encoding="utf-8")
    wanted = {"corepos", "offset"}
    return {
        node.targets[0].id: ast.literal_eval(node.value)
        for node in ast.parse(source).body
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
        and node.targets[0].id in wanted
    }


def draw_connectivity(data, output, plt, np):
    geometry = read_coordinates(data)
    positions, offsets = geometry["corepos"], geometry["offset"]
    positions["N"] = (-.99, -.53)
    offsets.update({
        1: (0, .23), 4: (0, .24), 9: (-.26, .26), 10: (.33, -.22),
        14: (.18, .15), 15: (.23, .02), 16: (-.30, -.11),
        17: (.12, .15), 20: (-.23, .10),
    })
    model = json.loads((data / "后续正推核验/完整连接与价态核验.json").read_text(encoding="utf-8"))
    labels = {value: key for key, value in model["letter_to_structural_number"].items()}
    labels["N"] = "氮"
    stages = [
        ("甲基邻域与局部片段", (
            (1, 2), (2, 3), (4, 3), (4, 5), (4, 18), (4, 19),
            (5, 6), (6, 7), (19, "N"), ("N", 20), ("N", 21), (21, 22), (16, 17),
        )),
        ("M 汇合两端，含氮 CH 接到 O", (
            (1, 10), (5, 10), (9, 10), (20, 10), (7, 20),
        )),
        ("J 接回含氧链两端", (
            (7, 8), (8, 9), (8, 14), (8, 15), (9, 11), (13, 14),
        )),
        ("接入双键，P 补齐含氧环", (
            (12, 16), (15, 16), (11, 12), (12, 13),
        )),
    ]
    # The numbered graph follows the manuscript's final numbering.
    final_reference = {
        (1, 2), (2, 3), (4, 3), (4, 5), (4, 18), (4, 19), (5, 6), (6, 7),
        (19, "N"), ("N", 20), ("N", 21), (21, 22), (16, 17), (1, 10),
        (5, 10), (9, 10), (20, 10), (7, 20), (7, 8), (8, 9), (8, 14),
        (8, 15), (9, 11), (13, 14), (12, 16), (15, 16), (11, 12), (12, 13),
    }
    final_edges = {edge for _, additions in stages for edge in additions}
    assert final_edges == final_reference
    from rdkit import Chem
    structure = (data / "后续正推核验/完整平面连接模型.mol").read_text(encoding="utf-8")
    mol = Chem.MolFromMolBlock(structure)
    def key(atom):
        return "N" if atom.GetSymbol() == "N" else atom.GetAtomMapNum()
    chemical_edges = {
        frozenset((key(b.GetBeginAtom()), key(b.GetEndAtom())))
        for b in mol.GetBonds()
        if all(a.GetSymbol() in {"C", "N"} for a in (b.GetBeginAtom(), b.GetEndAtom()))
        and not {key(b.GetBeginAtom()), key(b.GetEndAtom())} == {23, 24}
    }
    assert chemical_edges == {frozenset(e) for e in final_edges}

    fig, axes = plt.subplots(2, 2, figsize=(6.85, 4.65))
    fig.subplots_adjust(left=.04, right=.96, bottom=.095, top=.89, wspace=.13, hspace=.32)
    edges = []
    rear = {(4, 19), (19, "N"), ("N", 20), ("N", 21), (7, 20), (8, 14), (13, 14)}
    for k, (ax, (title, additions)) in enumerate(zip(axes.flat, stages)):
        edges.extend(additions)
        for edge in edges:
            a, b = edge
            p, q = (np.array(positions[n]) for n in edge)
            v = q - p
            cut = []
            if edge in rear:
                for other in set(edges) - rear:
                    if set(edge) & set(other):
                        continue
                    x, y = (np.array(positions[n]) for n in other)
                    linear = np.column_stack((v, x - y))
                    if abs(np.linalg.det(linear)) < 1e-8:
                        continue
                    t, u = np.linalg.solve(linear, x - p)
                    if .10 < t < .90 and 0 < u < 1:
                        cut.append((t - .075, t + .075))
            beginning, end = (.19, 1.) if a == "N" else (0., .81) if b == "N" else (0., 1.)
            spans = list(zip([beginning] + [s[1] for s in sorted(cut)],
                             [s[0] for s in sorted(cut)] + [end]))
            shifts = [np.zeros(2)]
            if edge == (16, 17):
                n = np.array([-v[1], v[0]]) / np.linalg.norm(v)
                shifts = [-.047 * n, .047 * n]
            new = edge in additions and k > 0
            for first, last in spans:
                if first < last:
                    for shift in shifts:
                        xy = np.array([p + first*v + shift, p + last*v + shift])
                        ax.plot(*xy.T, color="#176082" if new else "#454b50",
                                lw=1.07 if new else .72, solid_capstyle="round")
        for node in sorted({node for edge in edges for node in edge}, key=str):
            x, y = positions[node]
            dx, dy = offsets.get(node, (0, 0))
            ax.text(x + dx, y + dy, labels[node], ha="center", va="center",
                    fontsize=8.2 if node == "N" else 6.7, color="#17232a")
        ax.set(xlim=(-2.9, 3.77), ylim=(-2.7, 3.30), aspect="equal")
        ax.set_axis_off()
        ax.set_title(f"({chr(97+k)})  {title}", fontsize=9.1, pad=4)
    export(fig, output, "图21_骨架连接逐步合并")


def draw_noesy(data, output, plt, np):
    folder = data / "MestReNova文本导出"
    f1 = np.loadtxt(folder / "06_NOESY_axis_F1.txt")
    f2 = np.loadtxt(folder / "06_NOESY_axis_F2.txt")
    real = np.loadtxt(folder / "06_NOESY_real_matrix.tsv")
    assert real.shape == (f1.size, f2.size)
    fig, axes = plt.subplots(2, 2, figsize=(6.85, 3.95))
    fig.subplots_adjust(left=.12, right=.976, bottom=.14, top=.86, wspace=.27, hspace=.52)
    for i, (name, ylims, levels, peaks) in enumerate([
        ("H20", (3.305, 3.445), [600, 1100, 2000, 3600, 6400],
         [(4.0087, 3.3739), (4.0190, 3.3724)]),
        ("5.13 ppm 烯氢", (5.055, 5.191), [110, 170, 250, 370, 550],
         [(3.9913, 5.1347), (4.0015, 5.1245)]),
    ]):
        for j, (ax, (x, y, grid)) in enumerate(zip(axes[i], [
            (f1, f2, real.T), (f2, f1, real),
        ])):
            # Always draw the oxygenated coordinate horizontally.
            xcut = (x >= 3.91) & (x <= 4.09)
            ycut = (y >= ylims[0] - .01) & (y <= ylims[1] + .01)
            values = grid[np.ix_(ycut, xcut)]
            ax.contour(x[xcut], y[ycut], values, levels=-np.array(levels[::-1]),
                       colors="#245981", linewidths=.60, linestyles="solid")
            ax.contour(x[xcut], y[ycut], values, levels=levels,
                       colors="#a5544c", linewidths=.55, linestyles="dashed")
            ax.plot(*peaks[j], marker="+", ms=5, mew=.7, color="#181818")
            ax.set(xlim=(4.088, 3.914), ylim=ylims[::-1],
                   xticks=[4.08, 4.04, 4, 3.96, 3.92])
            ax.set_yticks([3.32, 3.36, 3.40, 3.44] if i == 0 else [5.06, 5.10, 5.14, 5.18])
            ax.tick_params(labelsize=7.2, length=2.5, pad=2)
            ax.set_title(f"({chr(97+2*i+j)})  {name} · {'原坐标' if j == 0 else '镜像'}",
                         fontsize=8.6, pad=9)
            ax.set_xlabel(r"$\delta_{\mathrm{H}}$" + f" (F{1+j}) / ppm", labelpad=1)
            ax.set_ylabel(r"$\delta_{\mathrm{H}}$" + f" (F{2-j}) / ppm", labelpad=2)
    export(fig, output, "图44_含氧氢空间相关与构型")


def export(fig, output, name):
    from audit_panel_alignment import require_matplotlib_panel_alignment
    stem = output / name
    require_matplotlib_panel_alignment(fig, json_out=stem.with_suffix(".alignment.json"), strict=True)
    for ext in (".pdf", ".svg", ".png"):
        fig.savefig(stem.with_suffix(ext), dpi=320, facecolor="white")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("project", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--figure-skill", type=Path, required=True)
    args = ap.parse_args()
    data = args.project.resolve() / "谱图文本提取"
    args.output.mkdir(parents=True, exist_ok=True)
    sys.path[:0] = [str(data / "分析工具包"), str(args.figure_skill / "scripts")]
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    plt.rcParams.update({
        "font.family": ["Arial", "Microsoft YaHei"],
        "font.size": 8,
        "axes.unicode_minus": False,
        "axes.linewidth": .6,
        "pdf.fonttype": 42,
        "svg.fonttype": "none",
    })
    draw_connectivity(data, args.output, plt, np)
    draw_noesy(data, args.output, plt, np)


if __name__ == "__main__":
    main()
