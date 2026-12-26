"""Compare the two C13 epimers of the illustrated cage using archived MMFF coordinates."""
import argparse
import csv
import json
import sys
from pathlib import Path


SITES = (4, 5, 7, 8, 9, 10, 12, 20)
PAIRS = ("H11_H20", "H13_H20", "H11_H17_min", "H13_H17_min")
MODEL = "CHI_TETRAHEDRAL_CW_CHI_TETRAHEDRAL_"
STEM = "图47_C13羟基的相对构型归属"


def stereocenter_signs(molfile, sites):
    """Orient the four neighbors by chemical identity across the two numbered MOLs."""
    import numpy as np
    from rdkit import Chem

    mol = Chem.MolFromMolBlock(molfile.read_text(encoding="utf-8"), removeHs=False)
    xyz = mol.GetConformer().GetPositions()
    def neighbor_key(atom):
        if atom.GetSymbol() == "C":
            return atom.GetAtomMapNum()
        return {"H": 0, "N": 100, "O": 200}[atom.GetSymbol()]

    signs = {}
    for center in mol.GetAtoms():
        carbon = center.GetAtomMapNum()
        if carbon not in sites:
            continue
        neighbors = sorted(center.GetNeighbors(), key=neighbor_key)
        assert len({neighbor_key(atom) for atom in neighbors}) == len(neighbors) == 4
        points = xyz[[atom.GetIdx() for atom in neighbors]]
        v = np.linalg.det(points[:3] - points[3])
        assert abs(v) > 1
        signs[carbon] = int(np.sign(v))
    assert set(signs) == set(sites)
    return signs


def parse_sources(data, output):
    import numpy as np
    base = data / "立体构型再核验_v015"
    stored = {
        "I": base / "构象比较_另一桥头取向/另一桥头取向的四种OH模型.json",
        "III": base / "构象比较/四种含氧位点构型的构象比较.json",
    }
    deoxy = data / "骨架排列核验_v026/加密采样"
    ids = {"I": 95, "III": 77}
    records, metrics, audit = [], {}, {}
    all_sites = SITES + (1, 11, 13, 15)
    for cage, js in stored.items():
        candidates = json.loads(js.read_text(encoding="utf-8"))["four_candidates"]
        reference = stereocenter_signs(deoxy / f"骨架排列_{ids[cage]:03d}.mol", SITES)
        compared = {}
        for ending in ("CCW", "CW"):
            key = MODEL + ending
            full = stereocenter_signs(js.parent / (key + ".mol"), all_sites)
            # The two archives represent opposite full-molecule enantiomers.
            # Align the C4 reference once, then test all eight skeletal centers.
            mirror_factor = reference[4] * full[4]
            assert {i: mirror_factor * full[i] for i in SITES} == reference
            compared[ending] = full
            runs = candidates[key]["conformers"]
            assert all(c["optimization_status"] == 0 for c in runs)
            for run in runs:
                records.append([cage, ending, run["cid"],
                                *[run["oxygenated_H_distances_A"][pair] for pair in PAIRS]])
            metrics[cage, ending] = {p: (min(r["oxygenated_H_distances_A"][p] for r in runs),
                                          max(r["oxygenated_H_distances_A"][p] for r in runs))
                                     for p in PAIRS}
            audit[cage + "_" + ending] = {"model": str(js.name), "source_key": key,
                                          "signed_volumes_sign": full, "deoxy_reference_signs": reference,
                                          "global_mirror_factor_for_comparison": mirror_factor,
                                          "runs": len(runs),
                                          "distances_A": metrics[cage, ending]}
        assert [i for i in all_sites if compared["CW"][i] != compared["CCW"][i]] == [13]
    illustration = (data / "adapt_reference_cif_v021.py").read_text(encoding="utf-8")
    assert "构象比较_另一桥头取向" in illustration and MODEL + "CCW.mol" in illustration
    scene_path = data.parent / "解谱作业_正推稿/NOE立体配图_v011/模型基准.json"
    scene = json.loads(scene_path.read_text(encoding="utf-8"))
    atoms = scene["atoms"]
    neighbors = [[] for atom in atoms]
    for bond in scene["bonds"]:
        a, b = bond["a"], bond["b"]
        neighbors[a].append(atoms[b])
        neighbors[b].append(atoms[a])
    model_signs = {}
    for i, atom in enumerate(atoms):
        if atom["element"] != "C" or int(atom["label"][1:]) not in all_sites:
            continue
        key = lambda neighbor: (int(neighbor["label"][1:]) if neighbor["element"] == "C"
                                else {"H": 0, "N": 100, "O": 200}[neighbor["element"]])
        ordered = sorted(neighbors[i], key=key)
        assert len({key(n) for n in ordered}) == len(ordered) == 4
        coord = np.array([n["xyz"] for n in ordered])
        model_signs[int(atom["label"][1:])] = int(np.sign(np.linalg.det(coord[:3] - coord[3])))
    relative = audit["I_CCW"]["signed_volumes_sign"]
    factor = model_signs[4] * relative[4]
    assert {i: val * factor for i, val in model_signs.items()} == relative
    audit["Fig46_scene_check"] = {"sites": model_signs, "direct_comparison_factor": factor}
    assert audit["I_CCW"]["runs"] == audit["I_CW"]["runs"] == 34
    with (output / "fig47_model_distances.tsv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f, delimiter="\t")
        writer.writerow(["cage", "C13_tag_in_archived_MOL_order", "conformer_id", *PAIRS])
        writer.writerows(records)
    (output / "fig47_model_mapping.json").write_text(json.dumps(audit, ensure_ascii=False,
                                                               indent=2), encoding="utf-8")
    return metrics


def draw(metrics, output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from audit_panel_alignment import require_matplotlib_panel_alignment

    plt.rcParams.update({
        "font.family": ["Arial", "Microsoft YaHei"], "font.size": 8.2,
        "axes.unicode_minus": False, "axes.linewidth": .58,
        "pdf.fonttype": 42, "svg.fonttype": "none",
    })
    fig, axes = plt.subplots(1, 2, figsize=(6.9, 2.88))
    fig.subplots_adjust(left=.09, right=.984, top=.74, bottom=.19, wspace=.26)
    colors = {"CCW": "#1f6384", "CW": "#6d5753"}
    labels = {"CCW": "13α–OH（图46）", "CW": "13β–OH（翻转 C13）"}
    for col, (ax, target) in enumerate(zip(axes, ("H20", "H17_min"))):
        for i, source in enumerate(("H11", "H13")):
            for j, ending in enumerate(("CCW", "CW")):
                y = 3.15 - 1.88*i - .79*j
                lower, upper = metrics["I", ending][source + "_" + target]
                ax.plot([lower, upper], [y, y], color=colors[ending], lw=1.8,
                        ls="-" if j == 0 else "--", solid_capstyle="butt")
                ax.plot([lower, upper], [y, y], ls="none", marker="|",
                        markersize=6, color=colors[ending], markeredgewidth=1)
                ax.text((lower + upper)/2, y+.18, f"{lower:.2f}–{upper:.2f}",
                        color=colors[ending], fontsize=7.35, ha="center", va="bottom")
        ax.set(xlim=(2.5, 5.05), ylim=(.19, 3.85), xticks=[2.5, 3, 3.5, 4, 4.5, 5],
               yticks=[2.91, 1.03], yticklabels=["H11", "H13"], xlabel="模型中的氢间距 / Å")
        ax.set_title(["(a)  与 H20 的间距", "(b)  与较近的末端烯氢 H17 的间距"][col],
                     fontsize=9.1, pad=8.2, loc="left")
        ax.axhline(1.93, linewidth=.55, color="#d4d9dc", zorder=0)
        ax.spines[["left", "top", "right"]].set_visible(False)
        ax.tick_params(axis="x", length=2.8, pad=2.5)
        ax.tick_params(axis="y", length=0, pad=3, labelsize=8.3)
    handles = [
        Line2D([0], [0], color=colors[k], lw=1.8, ls=ls, label=labels[k])
        for k, ls in (("CCW", "-"), ("CW", "--"))
    ]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(.5,.995), ncol=2,
               frameon=False, fontsize=8.7, handlelength=2.5, columnspacing=3.0)
    stem = output / STEM
    require_matplotlib_panel_alignment(fig, json_out=stem.with_suffix(".alignment.json"),
                                       strict=True)
    for ext in (".pdf", ".svg", ".png"):
        fig.savefig(stem.with_suffix(ext), dpi=600, facecolor="white")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--figure-skill", type=Path, required=True)
    args = parser.parse_args()
    data = args.project.resolve() / "谱图文本提取"
    args.output.mkdir(parents=True, exist_ok=True)
    sys.path[:0] = [str(data / "分析工具包"), str(args.figure_skill / "scripts")]
    draw(parse_sources(data, args.output), args.output)


if __name__ == "__main__":
    main()
