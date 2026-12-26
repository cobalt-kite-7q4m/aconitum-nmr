"""Draw Figure 9 from native HSQC and COSY real matrices. Run from any directory."""
import argparse
import csv
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--figure-skill", type=Path, required=True)
    args = parser.parse_args()
    data = args.project.resolve() / "谱图文本提取"
    source = data / "MestReNova文本导出"
    args.output.mkdir(parents=True, exist_ok=True)
    sys.path[:0] = [str(data / "分析工具包"), str(args.figure_skill / "scripts")]
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    from audit_panel_alignment import require_matplotlib_panel_alignment

    def matrix(stem):
        f1, f2 = [np.loadtxt(source / f"{stem}_axis_{axis}.txt") for axis in ("F1", "F2")]
        values = np.loadtxt(source / f"{stem}_real_matrix.tsv")
        assert values.shape == (len(f1), len(f2))
        return f1, f2, values

    c, h, hsqc = matrix("04_HSQC")
    h1, h2, cosy = matrix("05_COSY")
    plt.rcParams.update({
        "font.family": ["Arial", "Microsoft YaHei"], "font.size": 8,
        "axes.linewidth": .60, "pdf.fonttype": 42, "svg.fonttype": "none",
        "mathtext.fontset": "stix", "axes.unicode_minus": False,
    })
    ink = "#24333c"
    blue = "#15658b"
    gray = "#52616a"
    fig, (left, right) = plt.subplots(1, 2, figsize=(6.85, 4.12),
                                      gridspec_kw={"width_ratios": [1, 1.95]})
    fig.subplots_adjust(left=.098, right=.972, top=.88, bottom=.15, wspace=.25)
    for ax in (left, right):
        ax.tick_params(labelsize=7.2, length=2.7, pad=2.5, color=gray)
        ax.set_xlabel(r"$\delta_{\mathrm{H}}$ (F2) / ppm", fontsize=8)
    left.set_title("(a)  1.05 ppm 区的两个直接碳氢相关", fontsize=8.5, pad=10)
    right.set_title("(b)  甲基 COSY 与不同碳行的 HSQC 剖面", fontsize=8.5, pad=10)
    xsel = (h >= .916) & (h <= 1.184)
    ysel = (c >= 9.0) & (c <= 36.2)
    z = hsqc[np.ix_(ysel, xsel)]
    levels = [350, 700, 1200, 2000, 3200, 4500]
    left.contour(h[xsel], c[ysel], z, levels=levels, colors=blue, linewidths=.72)
    left.set(xlim=(1.168,.927), ylim=(35.6,9.2), xticks=[1.15,1.10,1.05,1.00,.95],
             yticks=[12,16,20,24,28,32], ylabel=r"$\delta_{\mathrm{C}}$ (F1) / ppm")
    left.text(1.161, 11.65, r"X   $\mathrm{CH}_{3}$", fontsize=8, color=ink)
    left.text(1.161, 29.6, r"S   $\mathrm{CH}_{2}$", fontsize=8, color=ink)

    traces = [
        ("COSY", "¹H  1.047 ppm", h1, h2, cosy, 1.047, 3, blue),
        ("HSQC · K/L", "¹³C  51.07 ppm", c, h, hsqc, 51.07, 2, blue),
        ("HSQC · I", "¹³C  57.51 ppm", c, h, hsqc, 57.51, 1, gray),
        ("HSQC · T", "¹³C  26.57 ppm", c, h, hsqc, 26.57, 0, gray),
    ]
    records = []
    for title, row_label, axis1, axis2, grid, target, offset, color in traces:
        r = np.argmin(abs(axis1-target))
        mask = (axis2 >= 2.31) & (axis2 <= 2.71)
        x, raw = axis2[mask], grid[r, mask]
        normalized = raw / raw.max() * .62
        right.plot(x, offset+normalized, color=color, lw=.9, solid_joinstyle="round")
        right.text(2.715, offset+.58, title, ha="left", fontsize=7.9, color=ink,
                   fontweight="bold")
        right.text(2.715, offset+.37, row_label, ha="left", fontsize=7.0, color=gray)
        records.extend((title, axis1[r], xval, yval) for xval, yval in zip(x, raw))
    for xval in (2.5285, 2.4065):
        right.vlines(xval, 1.98, 3.73, colors="#6b8290", linestyles=(0,(2,3)), lw=.62,
                     zorder=0)
        right.text(xval, 3.80, f"{xval:.2f}", ha="center", fontsize=7.2, color=blue)
    right.set(xlim=(2.725,2.315), ylim=(-.17,4.05), yticks=[],
              xticks=[2.7,2.65,2.6,2.55,2.5,2.45,2.4,2.35])
    right.spines[["top","left","right"]].set_visible(False)
    stem = args.output / "图09_乙基片段的证据"
    with (args.output/"图09_未归一化剖面.tsv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t")
        writer.writerow(["谱及碳行","实际F1_ppm","F2_1H_ppm","实部原始强度"])
        writer.writerows(records)
    require_matplotlib_panel_alignment(fig, json_out=stem.with_suffix(".alignment.json"),
        panel_ids=["a","b"], strict=True, exemptions=[
            {"panels":["a","b"], "checks":["panel-width"],
             "reason":"The common-axis trace panel needs extra width for the close proton shifts."}
        ])
    for ext in (".pdf",".svg",".png"):
        fig.savefig(stem.with_suffix(ext), dpi=360, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
