"""Plot three measured proton traces and report the apparent line spacings."""

import argparse
import csv
import json
import sys
from pathlib import Path


def native_maxima(ppm, signal, windows):
    maxima = []
    for low, high in windows:
        candidates = [i for i in range(1, len(ppm) - 1) if low <= ppm[i] <= high
                      and signal[i - 1] < signal[i] > signal[i + 1]]
        if not candidates:
            raise ValueError(f"No local maximum within {low} to {high} ppm")
        maxima.append(max(candidates, key=lambda i: signal[i]))
    return maxima


def bracket(ax, left, right, y, label):
    ink = "#20587a"
    ax.plot([left, left, right, right], [y - .055, y, y, y - .055],
            color=ink, lw=.75, solid_capstyle="butt")
    ax.text((left + right) / 2, y + .045, label, ha="center", va="bottom",
            fontsize=8, color=ink)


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

    plt.rcParams.update({"font.family": ["Arial", "Microsoft YaHei"], "font.size": 8,
                         "axes.linewidth": .65, "axes.unicode_minus": False,
                         "svg.fonttype": "none", "pdf.fonttype": 42})
    folder = data / "MestReNova文本导出"
    ppm = np.loadtxt(folder / "01_1H_axis_F1.txt")
    signal = np.loadtxt(folder / "01_1H_real.txt")
    freq = json.loads((folder / "01_1H_metadata.json").read_text(encoding="utf-8"))["axes"][0]["frequency_MHz"]
    # Split each group visually at the valleys, then locate the native maxima.
    traces = [
        ("H1", (5.325, 5.237), [(5.29, 5.299), (5.276, 5.282), (5.265, 5.273), (5.249, 5.255)],
         [(0, 2, 1.61), (1, 3, 1.17)], [5.32, 5.30, 5.28, 5.26, 5.24], 2.62),
        ("H9", (1.677, 1.621), [(1.657, 1.665), (1.634, 1.642)],
         [(0, 1, 1.23)], [1.67, 1.65, 1.63], 1.73),
        ("H12", (2.931, 2.871), [(2.913, 2.919), (2.905, 2.911), (2.891, 2.898), (2.882, 2.889)],
         [(0, 2, 1.58), (2, 3, 1.17)], [2.93, 2.91, 2.89, 2.87], 2.02),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(176 / 25.4, 58 / 25.4))
    fig.subplots_adjust(left=.04, right=.977, bottom=.24, top=.81, wspace=.24)
    rows = []
    for k, (ax, (name, limits, windows, guides, ticks, ymax)) in enumerate(zip(axes, traces)):
        peaks = native_maxima(ppm, signal, windows)
        scale = max(signal[i] for i in peaks)
        inside = (ppm <= limits[0]) & (ppm >= limits[1])
        ax.plot(ppm[inside], signal[inside] / scale, color="#252e34", lw=.9)
        for i in peaks:
            ax.plot(ppm[i], signal[i] / scale, marker="o", ms=2.8,
                    markeredgewidth=0, color="#20587a")
        for a, b, height in guides:
            hz = abs(ppm[peaks[a]] - ppm[peaks[b]]) * freq
            bracket(ax, ppm[peaks[a]], ppm[peaks[b]], height, f"{hz:.1f} Hz")
        if name == "H1":
            other, = native_maxima(ppm, signal, [(5.306, 5.314)])
            ax.text(ppm[other], signal[other] / scale + .10, "H17",
                    ha="center", color="#49555a", fontsize=7)
        for line1, index in enumerate(peaks):
            for line2 in range(line1 + 1, len(peaks)):
                other = peaks[line2]
                rows.append([name, line1 + 1, line2 + 1, f"{ppm[index]:.7f}",
                             f"{ppm[other]:.7f}", f"{abs(ppm[index] - ppm[other]) * freq:.4f}"])
        ax.set(xlim=limits, ylim=(-.05, ymax), yticks=[], xticks=[t for t in ticks if limits[1] <= t <= limits[0]])
        ax.spines[["left", "right", "top"]].set_visible(False)
        ax.tick_params(axis="x", length=2.5, pad=3, labelsize=8)
        ax.set_title(f"({chr(97 + k)})  {name}", loc="left", fontsize=10, pad=8)
        ax.set_xlabel(r"$\delta_{\mathrm{H}}$ / ppm", labelpad=4)
    args.output.mkdir(parents=True, exist_ok=True)
    base = args.output / "图42_相邻CH的主裂分"
    require_matplotlib_panel_alignment(fig, json_out=base.with_suffix(".alignment.json"), strict=True)
    fig.savefig(base.with_suffix(".pdf"), facecolor="white")
    fig.savefig(base.with_suffix(".svg"), facecolor="white")
    fig.savefig(base.with_suffix(".png"), dpi=600, facecolor="white")
    plt.close(fig)
    with (args.output / "图42_峰顶与线距.tsv").open("w", newline="", encoding="utf-8-sig") as f:
        out = csv.writer(f, delimiter="\t")
        out.writerow(["氢", "谱线一", "谱线二", "δ一_ppm", "δ二_ppm", "间距_Hz"])
        out.writerows(rows)


if __name__ == "__main__":
    main()
