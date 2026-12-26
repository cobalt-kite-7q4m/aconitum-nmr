"""Align the bridgehead carbon references with native HMBC traces and alkene controls."""
import argparse
import csv
import sys
from pathlib import Path


def get_args():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("project", type=Path, help="Assignment workspace")
    ap.add_argument("output", type=Path, help="Folder for figure, SVG, PDF and verification data")
    ap.add_argument("--figure-skill", type=Path, required=True)
    return ap.parse_args()


def axis_region(axis, low, high):
    return (axis >= low) & (axis <= high)


def raw_peak(np, carbons, protons, matrix, carbon_limits, proton_limits):
    ci = np.where(axis_region(carbons, *carbon_limits))[0]
    hi = np.where(axis_region(protons, *proton_limits))[0]
    window = matrix[np.ix_(ci, hi)]
    a, b = np.unravel_index(np.argmax(np.abs(window)), window.shape)
    return ci[a], hi[b]


def draw(args):
    args.output.mkdir(parents=True, exist_ok=True)
    source = args.project.resolve() / "谱图文本提取"
    sys.path[:0] = [str(source / "分析工具包"), str(args.figure_skill / "scripts")]
    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FormatStrFormatter
    from audit_panel_alignment import require_matplotlib_panel_alignment

    plt.rcParams.update({"font.family": ["Arial", "Microsoft YaHei"],
                         "font.size": 8, "axes.unicode_minus": False, "axes.linewidth": .55,
                         "pdf.fonttype": 42, "svg.fonttype": "none", "mathtext.fontset": "stix"})
    folder = source / "MestReNova文本导出"
    xcarbon = np.loadtxt(folder / "02_13C_axis_F1.txt")
    ycarbon = np.loadtxt(folder / "02_13C_real.txt")
    carbons = np.loadtxt(folder / "07_HMBC_axis_F1.txt")
    protons = np.loadtxt(folder / "07_HMBC_axis_F2.txt")
    matrix = np.loadtxt(folder / "07_HMBC_real_matrix.tsv")
    assert matrix.shape == (carbons.size, protons.size)
    assert np.all(np.diff(carbons) < 0) and np.all(np.diff(protons) < 0)
    fig, axes = plt.subplots(2, 2, figsize=(6.85, 3.67))
    fig.subplots_adjust(left=.083, right=.976, bottom=.149, top=.885, wspace=.31, hspace=.68)
    carbon_ax, alkene_ax = axes[0]
    bridge_ax, center_ax = axes[1]
    blue, ink, rust, faint = "#205d7d", "#273943", "#a15547", "#a8abb0"

    ref_peaks = []
    for label, candidate in [("J",51.53),("K",50.96),("L",50.90),("M",50.25)]:
        selection = np.where(axis_region(xcarbon,candidate-.028,candidate+.028))[0]
        i = selection[np.argmax(ycarbon[selection])]
        ref_peaks.append((label, xcarbon[i], ycarbon[i]))

    in_view = axis_region(xcarbon, 48.35, 53.7)
    maximum = ycarbon[in_view].max()
    carbon_ax.plot(xcarbon[in_view], ycarbon[in_view]/maximum, color=ink, lw=.85)
    carbon_ax.set_ylim(-.08,1.42)
    carbon_ax.set_yticks([])
    for label,i in [("J",0),("K / L",1),("M",3)]:
        # K and L are close; the shared label leaves both sampled peaks unobscured.
        x = (ref_peaks[1][1]+ref_peaks[2][1])/2 if i==1 else ref_peaks[i][1]
        y = max(ref_peaks[1][2],ref_peaks[2][2])/maximum if i==1 else ref_peaks[i][2]/maximum
        carbon_ax.text(x,y+.12,label,ha="center",va="bottom",
                       fontsize=7.7,weight="bold",color=ink)
    traces = []
    for label, proton_window, baseline, color in [
        ("E", (5.252,5.296), 1.18, blue), ("S", (1.865,1.94), .06, rust)]:
        i, j = raw_peak(np,carbons,protons,matrix,(49.6,52.4),proton_window)
        traces.append((label,i,j,baseline,color))

    cuts = axis_region(carbons, 48.05, 54.0)
    for _,x,_ in (ref_peaks[0],ref_peaks[-1]):
        bridge_ax.axvline(x,color=faint,lw=.55,ls=":",zorder=0)
    scale = max(matrix[i,j] for _,i,j,_,_ in traces)
    for label,i,j,baseline,color in traces:
        intensity = matrix[cuts,j]/scale
        bridge_ax.plot(carbons[cuts],baseline+intensity,color=color,lw=.85,marker="o",
                       markersize=2.6,markeredgewidth=0)
        bridge_ax.annotate(f"{label}   {carbons[i]:.2f}",(carbons[i],baseline+matrix[i,j]/scale),
                            xytext=(0,4),textcoords="offset points",ha="right",va="bottom",
                            fontsize=7.1,weight="bold",color=color)
    bridge_ax.set(ylim=(-.15,2.72),yticks=[])
    label_c = r"$\delta_{\mathrm{C}}$ / ppm"
    for ax in [carbon_ax,bridge_ax]:
        ax.set(xlim=(53.4,48.6),xticks=[53,52,51,50,49])
        ax.xaxis.set_major_formatter(FormatStrFormatter("%.1f"))
        ax.spines[["left","right","top"]].set_visible(False)
        ax.tick_params(length=2.4,pad=2,labelsize=7.2)
    bridge_ax.set_xlabel(label_c,labelpad=1)

    # The two right panels use the same carbon interval, native matrix and signed contour levels.
    levels = np.array([45,65,90,130,180])
    peak_b = []
    for ax,title,window,limits,yticks in [
        (alkene_ax,"(c)  5.13 ppm 烯氢对 B 的相关", (5.10,5.16), (5.076,5.186), [5.10,5.13,5.16]),
        (center_ax,"(d)  P 氢对 B 的相关", (2.865,2.95), (2.846,2.956), [2.87,2.90,2.93])]:
        iz = axis_region(carbons, 148.35,159.65)
        jz = axis_region(protons, limits[0]-.009,limits[1]+.009)
        z = matrix[np.ix_(iz,jz)].T
        args_contour=(carbons[iz],protons[jz],z)
        ax.contour(*args_contour,levels=levels,colors=blue,linewidths=.64,linestyles="solid")
        ax.contour(*args_contour,levels=-levels[::-1],colors=rust,linewidths=.54,linestyles="dashed")
        ax.axvline(153.99,color=faint,lw=.55,ls=":",zorder=0)
        i,j=raw_peak(np,carbons,protons,matrix,(152.5,155.5),window)
        peak_b.append((title,i,j))
        ax.plot(carbons[i],protons[j],marker="+",color=ink,mew=.75,ms=5.4)
        ax.set(xlim=(159,149),xticks=[158,156,154,152,150],ylim=limits,yticks=yticks)
        ax.yaxis.set_major_formatter(FormatStrFormatter("%.2f"))
        ax.tick_params(length=2.4,pad=2,labelsize=7.0)
        ax.set_ylabel(r"$\delta_{\mathrm{H}}$ / ppm",labelpad=2)
        ax.set_title(title,fontsize=9.0,loc="left",pad=7)
    center_ax.set_xlabel(label_c,labelpad=1)
    carbon_ax.set_title("(a)  桥头区的一维 ¹³C 谱",loc="left",pad=7,fontsize=9.0)
    bridge_ax.set_title("(b)  E、S 氢的 HMBC 碳维切片",loc="left",pad=7,fontsize=9.0)

    stem=args.output / "图16_桥头配对与双键支点"
    require_matplotlib_panel_alignment(fig,json_out=stem.with_suffix(".alignment.json"),strict=True)
    for ext in [".pdf",".svg",".png"]:
        fig.savefig(stem.with_suffix(ext),dpi=600,facecolor="white")
    with (args.output/"图16_采样与峰顶.tsv").open("w",encoding="utf-8-sig",newline="") as fd:
        wr=csv.writer(fd,delimiter="\t")
        wr.writerow(["图区","碳坐标_ppm","氢坐标_ppm","原始实数强度"])
        for name,x,y in ref_peaks:
            wr.writerow([name,f"{x:.6f}","",f"{y:.3f}"])
        for name,i,j,*_ in traces+peak_b:
            wr.writerow([name,f"{carbons[i]:.6f}",f"{protons[j]:.6f}",f"{matrix[i,j]:.3f}"])
        wr.writerow(["HMBC F1 点距",f"{np.abs(np.diff(carbons)).mean():.6f}"])
    plt.close(fig)


if __name__ == "__main__":
    draw(get_args())

