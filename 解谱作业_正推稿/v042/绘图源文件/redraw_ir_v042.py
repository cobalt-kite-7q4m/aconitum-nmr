"""Draw the IR trace previously digitized from the assignment image."""

import argparse
import csv
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--figure-skill", required=True, type=Path)
    args = parser.parse_args()
    data = args.project.resolve() / "谱图文本提取"
    sys.path[:0] = [str(data / "分析工具包"), str(args.figure_skill / "scripts")]
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    from audit_panel_alignment import require_matplotlib_panel_alignment

    plt.rcParams.update({
        "font.family": ["Arial", "Microsoft YaHei", "DejaVu Sans"], "font.size": 9.1,
        "axes.linewidth": .65, "svg.fonttype": "none", "pdf.fonttype": 42,
        "mathtext.fontset": "stix", "axes.unicode_minus": False,
    })
    folder = data / "MestReNova文本导出"
    with (folder / "00_IR_曲线近似数字化.tsv").open(encoding="utf-8-sig") as fd:
        rows = list(csv.reader(fd, delimiter="\t"))[1:]
    wavenumber, transmittance = np.array([[float(row[0]), float(row[1])] for row in rows]).T
    assert np.all(np.diff(wavenumber) < 0)
    with (folder / "00_IR_图片标注峰.tsv").open(encoding="utf-8-sig") as fd:
        labeled = [float(row[0]) for row in list(csv.reader(fd, delimiter="\t"))[1:]]

    fig, ax = plt.subplots(figsize=(176/25.4, 76/25.4))
    fig.subplots_adjust(left=.118, right=.974, bottom=.19, top=.95)
    ax.plot(wavenumber, transmittance, lw=.85, color="#253b56")
    ink = "#345879"
    # Each arrow points to the digitized trace at the labeled wavenumber.
    for index, xtext, ytext in [(0, 3430, 102.8), (1, 2920, 91.0),
                                (2, 1940, 90.5), (3, 1510, 102.8),
                                (9, 869, 90.3)]:
        label = labeled[index]
        i = np.argmin(np.abs(wavenumber - label))
        ax.annotate(str(round(label)), xy=(label, transmittance[i]), xytext=(xtext, ytext),
                    ha="center", va="center", fontsize=8.7, color=ink,
                    arrowprops={"arrowstyle": "-", "color": "#627a91", "lw": .65,
                                "shrinkA": 4, "shrinkB": 3})
    ax.set(xlim=(4000, 400), ylim=(88.5, 105), xlabel="波数 / cm⁻¹",
           ylabel="透过率 / %", xticks=[4000, 3500, 3000, 2500, 2000, 1500, 1000, 400],
           yticks=[90, 95, 100])
    ax.tick_params(length=3, width=.65)
    ax.spines[["top", "right"]].set_visible(False)
    args.output.mkdir(parents=True, exist_ok=True)
    stem = args.output / "图01_原题IR"
    require_matplotlib_panel_alignment(fig, json_out=stem.with_suffix(".alignment.json"), strict=True)
    fig.savefig(stem.with_suffix(".pdf"), facecolor="white")
    fig.savefig(stem.with_suffix(".svg"), facecolor="white")
    fig.savefig(stem.with_suffix(".png"), dpi=600, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
