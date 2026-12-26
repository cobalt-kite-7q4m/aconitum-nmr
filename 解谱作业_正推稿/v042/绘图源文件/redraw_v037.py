"""Render revised figures from the workspace's spectra, coordinates and saved drawing recipes."""

import argparse
import ast
import importlib.util
import json
import math
import re
import subprocess
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[3])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--figures", type=int, nargs="+")
    parser.add_argument("--pdf", action="store_true", help="Also export an embeddable vector PDF.")
    parser.add_argument("--acs", type=Path, default=Path.home() / ".codex/skills/acs-structure-drawing/scripts/draw_structure.py")
    args = parser.parse_args()
    project = args.project.resolve()
    data = project / "谱图文本提取"
    previous = project / "解谱作业_正推稿/v036/配图"
    args.output.mkdir(parents=True)
    sys.path.insert(0, str(data / "分析工具包"))

    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import to_rgb
    from matplotlib.font_manager import fontManager
    from matplotlib.lines import Line2D
    from matplotlib.patches import Circle, FancyBboxPatch
    from matplotlib.text import Text
    from PIL import Image
    from rdkit import Chem
    from rdkit.Geometry import Point3D

    fontManager.addfont("C:/Windows/Fonts/msyh.ttc")
    plt.rcParams.update({
        "font.family": ["Microsoft YaHei", "Arial"],
        "font.size": 12,
        "axes.unicode_minus": False,
        "mathtext.fontset": "stixsans",
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
        "savefig.facecolor": "white",
    })
    figures = {int(path.name[1:3]): path.stem for path in previous.glob("图*.png")}
    requested = set(args.figures or (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15,
                                     16, 17, 18, 19, 20, 24, 25, 27, 35, 36, 42, 44))
    revised = {}

    def notation(value):
        value = re.sub(r"(?<![A-Za-z0-9])(CH(?:Cl)?)([23])(?!\d)",
                       lambda m: rf"$\mathrm{{{m[1]}}}_{{{m[2]}}}$", value)
        value = re.sub(r"δ([CH])", lambda m: rf"$\delta_{{\mathrm{{{m[1]}}}}}$", value)
        value = re.sub(r"(?<![A-Za-z0-9])(1H|13C)(?=\s*谱)",
                       lambda m: rf"$^{{{m[1][:-1]}}}\mathrm{{{m[1][-1]}}}$", value)
        value = re.sub(r"kcal mol(?:−|-|⁻)1", r"kcal mol$^{-1}$", value)
        return value

    def write_figure(fig, number, source):
        if number == 11:
            for ax in fig.axes:
                words = [notation(label.get_text()) for label in ax.get_xticklabels()]
                ax.set_xticks(ax.get_xticks(), words)
        for text in fig.findobj(match=Text):
            text.set_text(notation(text.get_text()))
        stem = figures[number]
        fig.savefig(args.output / f"{stem}.png", dpi=320, bbox_inches="tight", pad_inches=0.035)
        fig.savefig(args.output / f"{stem}.svg", bbox_inches="tight", pad_inches=0.035)
        if args.pdf:
            fig.savefig(args.output / f"{stem}.pdf", bbox_inches="tight", pad_inches=0.035)
        plt.close(fig)
        revised[number] = source

    # Run only the selected recipes. Legacy module entry points create older version folders.
    def read_recipe(filename):
        return ast.parse((data / filename).read_text(encoding="utf-8"), filename=filename)

    def functions(filename, names, scope):
        tree = read_recipe(filename)
        nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
        if {node.name for node in nodes} != set(names):
            raise ValueError(f"Missing function in {filename}: {names}")
        exec(compile(ast.Module(body=nodes, type_ignores=[]), filename, "exec"), scope)

    def figure_recipe(filename, suffix, number, scope, remove=None):
        tree = read_recipe(filename)
        found = [
            i for i, node in enumerate(tree.body)
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call)
            and isinstance(node.value.func, ast.Name) and node.value.func.id == "save"
            and isinstance(node.value.args[-1], ast.Constant) and node.value.args[-1].value.endswith(suffix)
        ]
        if len(found) != 1:
            raise ValueError(f"Expected one drawing recipe for {suffix} in {filename}")
        end = found[0]
        start = next(i for i in range(end - 1, -1, -1) if isinstance(tree.body[i], ast.Assign)
                     and re.match(r"^fig\b", ast.unparse(tree.body[i]))
                     and re.search(r"plt\.(?:figure|subplots)\(", ast.unparse(tree.body[i])))
        src = [ast.unparse(node) for node in tree.body[start:end]]
        if remove:
            src = remove(src)
        exec(compile("\n".join(src), filename, "exec"), scope)
        write_figure(scope["fig"], number, filename)

    def draw_local_fragments():
        fig = plt.figure(figsize=(7.45, 2.43))
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set(xlim=(0, 536.4), ylim=(0, 174.96), aspect="equal")
        ax.set_axis_off()
        ink, peak = "#202326", "#264d6f"
        bond_length = 24
        dx, dy = bond_length / 2, bond_length * math.sqrt(3) / 2
        fragments = [
            ("末端亚甲基", "*C(*)=C", [(50-dx,88+dy),(50,88),(50-dx,88-dy),(74,88)], "B、C", "153.99, 111.95"),
            ("乙酸酯", "*C(*)OC(=O)C", [(213-dx,89+dy),(213,89),(213-dx,89-dy),(237,89),
                                             (237+dx,89+dy),(237,89+2*dy),(237+dx+24,89+dy)], "E、A、W", "75.26, 171.61, 22.06"),
            ("乙基与候选 N–L 键", "*CC", [(398,93),(422,93),(422+dx,93-dy)], "L、X", "50.90, 13.66"),
        ]
        acs_spec = importlib.util.spec_from_file_location("acs_structure", args.acs)
        acs = importlib.util.module_from_spec(acs_spec)
        acs_spec.loader.exec_module(acs)

        def atom_label(x, y, label):
            ax.text(x, y, label, ha="center", va="center", fontsize=11, color=ink, fontfamily="Arial")

        def peak_label(x, y, label):
            ax.text(x, y, label, ha="center", va="center", fontsize=9.5, color=peak, fontfamily="Arial")

        for index, (title, smiles, loc, labels, shifts) in enumerate(fragments):
            # The same coordinates drive the checked molecular graph and the publication vector panel.
            mol = Chem.MolFromSmiles(smiles)
            coord = Chem.Conformer(mol.GetNumAtoms())
            coord.Set3D(False)
            for i, (x, y) in enumerate(loc):
                coord.SetAtomPosition(i, Point3D(x, y, 0))
            mol.AddConformer(coord)
            assert all(abs(math.dist(loc[b.GetBeginAtomIdx()], loc[b.GetEndAtomIdx()]) - bond_length) < 1e-7
                       for b in mol.GetBonds())
            if index == 0:
                assert [mol.GetAtomWithIdx(k).GetTotalNumHs() for k in (1, 3)] == [0, 2]
            elif index == 1:
                assert mol.GetAtomWithIdx(1).GetTotalNumHs() == 1
            else:
                assert [mol.GetAtomWithIdx(k).GetTotalNumHs() for k in (1, 2)] == [2, 3]
            native_xml = acs.acs_cdxml(mol)
            native_xml = native_xml.replace('Element="0"', 'NodeType="GenericNickname" GenericNickname="R"')
            native_xml = re.sub(r"<page\b", '<page BoundingBox="0 0 120 100"', native_xml, count=1)
            native = Chem.MolsFromCDXML(native_xml)
            if len(native) != 1 or acs.structure_key(native[0]) != acs.structure_key(mol):
                raise ValueError("The editable fragment differs from its verified connectivity")
            (args.output / f"图10_{chr(97 + index)}_ACS.cdxml").write_text(native_xml, encoding="utf-8")
            shift_x = [27, 18, 12][index]
            loc = [(x + shift_x, y) for x, y in loc]
            typed = {0: r"R$^{1}$", 2: r"R$^{2}$"} if index < 2 else {0: "N"}
            if index == 0:
                typed[3] = r"$\mathrm{CH}_2$"
            if index == 1:
                typed.update({3: "O", 5: "O"})
            for bond in mol.GetBonds():
                left, right = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
                p, q = np.array(loc[left], dtype=float), np.array(loc[right], dtype=float)
                direction = (q - p) / bond_length
                clearance = {0: 10, 2: 11} if index < 2 else {0: 7}
                if index == 0:
                    clearance[3] = 12
                if left in typed:
                    p += direction * clearance.get(left, 7)
                if right in typed:
                    q -= direction * clearance.get(right, 7)
                perp = np.array([-direction[1], direction[0]])
                tracks = (-1.5, 1.5) if bond.GetBondTypeAsDouble() == 2 else (0,)
                for offset in tracks:
                    start, end = p + perp * offset, q + perp * offset
                    ls = (0, (3.0, 2.4)) if index == 2 and left == 0 else "-"
                    ax.plot([start[0], end[0]], [start[1], end[1]], color=ink, lw=.78, ls=ls)
            for atom, name in typed.items():
                atom_label(*loc[atom], name)
            annotation = [(1, 7, 12, "B"), (3, 5, 14, "C")] if index == 0 else (
                [(1, 0, -13, "E"), (4, 12, -10, "A"), (6, 5, 10, "W")] if index == 1
                else [(1, 0, 12, "L"), (2, 10, -1, "X")]
            )
            for atom, ox, oy, tag in annotation:
                x, y = loc[atom]
                peak_label(x + ox, y + oy, tag)
            start = 5 + index * 178
            ax.text(start, 160, f"({chr(97 + index)})", fontfamily="Arial", fontsize=10, fontweight="bold", color=ink)
            ax.text(start + 23, 160, title, fontsize=10.8, color=ink)
            ax.plot([start, start+162], [150,150], lw=.52, color="#aab6bf")
            ax.text(start + 83, 34, labels, ha="center", fontsize=9.5, color=peak)
            ax.text(start + 83, 17, rf"$\delta_{{\mathrm{{C}}}}$ / ppm   {shifts}", ha="center", fontsize=9.2, color=ink)
        write_figure(fig, 10, "受核磁约束的局部连接与 ACS 结构式")

    if 10 in requested:
        draw_local_fragments()

    def fix_methyl_label():
        source = project / "解谱作业_正推稿/v030/矢量原图/图37_C18甲基与H5的空间参照与三维对照.svg"
        svg = source.read_text(encoding="utf-8")
        before, marker, rest = svg.partition("<!-- H3-18 -->")
        if not marker:
            raise ValueError("Missing methyl label in the saved vector figure")
        label, end, rest = rest.partition("</g>")
        for old, new in [
            ("translate(82.125 0)", "translate(82.125 -15) scale(0.72)"),
            ("translate(143.796875 0)", "translate(128.38 0)"),
            ("translate(187.453125 0)", "translate(172.04 0)"),
            ("translate(249.125 0)", "translate(233.71 0)"),
        ]:
            if label.count(old) != 1:
                raise ValueError(f"Unexpected glyph placement: {old}")
            label = label.replace(old, new)
        svg_path = args.output / (figures[36] + ".svg")
        png_path = svg_path.with_suffix(".png")
        svg_path.write_text(before + "<!-- H₃-18 -->" + label + end + rest, encoding="utf-8")
        node = Path.home() / ".cache/codex-runtimes/codex-primary-runtime/dependencies/node"
        with Image.open(previous / (figures[36] + ".png")) as original:
            width = original.width
        js = ("require(process.argv[1])(process.argv[2], {density: 96})"
              ".resize({width: Number(process.argv[4])}).png().toFile(process.argv[3])"
              ".catch(e=>{console.error(e);process.exitCode=1})")
        subprocess.run([str(node / "bin/node.exe"), "-e", js, str(node / "node_modules/sharp"),
                        str(svg_path), str(png_path), str(width)], check=True)
        revised[36] = str(source.relative_to(project))

    if 36 in requested:
        fix_methyl_label()

    def write_record():
        (args.output / "绘图来源.json").write_text(json.dumps(revised, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if set(revised) != requested:
            raise ValueError(f"No drawing recipe for figures: {sorted(requested - set(revised))}")
        print("Figures redrawn:", ", ".join(map(str, sorted(revised))))

    if requested <= {10, 36}:
        write_record()
        return

    spectra = data / "MestReNova文本导出"
    one = {s: (np.loadtxt(spectra / f"{s}_axis_F1.txt"), np.loadtxt(spectra / f"{s}_real.txt"))
           for s in ["01_1H", "02_13C", "03_DEPT135"]}
    two = {s: (np.loadtxt(spectra / f"{s}_axis_F1.txt"), np.loadtxt(spectra / f"{s}_axis_F2.txt"),
               np.loadtxt(spectra / f"{s}_real_matrix.tsv"))
           for s in ["04_HSQC", "05_COSY", "06_NOESY", "07_HMBC"]}
    scope = dict(plt=plt, np=np, one=one, two=two, Line2D=Line2D, FancyBboxPatch=FancyBboxPatch)
    scope["xx"], scope["yy"] = one["01_1H"]
    homework = "prepare_homework_figures.py"
    continuation = "prepare_continuation_figures_v008.py"
    strict = "synthesis_figures_v012b.py"
    referee = "referee_figures_v013.py"
    reader = "reader_new_figures_v010.py"
    functions(homework, ["line", "contour"], scope)
    functions(reader, ["chain"], scope)
    functions(strict, ["node"], scope)
    functions(referee, ["text_node"], scope)
    functions(reader, ["box"], scope)

    old_line = scope["line"]

    def line(ax, stem, *args, **kwargs):
        old_line(ax, stem, *args, **kwargs)
        ax.set_xlabel("δH / ppm" if stem == "01_1H" else "δC / ppm")

    scope["line"] = line
    labels = {
        "HSQC 尚不能分开两个碳": "HSQC 中的合并碳区相关",
        "4.00 ppm 的两个碳相关尚未分开": "4.00 ppm 的合并碳氢相关",
        "HMBC 中需核查的一键耦合残留": "HMBC 中的一键耦合残留形状",
        "NOESY 中的不同相位需要分别核查": "NOESY 中的正负相位相关",
    }

    def preserved_homework(lines):
        code = "\n".join(lines)
        for a, b in labels.items():
            code = code.replace(a, b)
        return code.splitlines()

    def three_shown_spectra(lines):
        return [line.replace("subplots(4, 1", "subplots(3, 1").replace("11.4, 8.8", "11.4, 7.4")
                for line in lines if "axes[3]" not in line]

    recipes = [
        (2, homework, "一维谱总览.png", three_shown_spectra),
        (3, homework, "近邻碳与HSQC分辨率.png", preserved_homework),
        (4, homework, "谱线数与氢数.png", None),
        (5, homework, "HSQC总览与重叠区.png", preserved_homework),
        (6, homework, "二维谱中的相位与残留.png", preserved_homework),
        (7, homework, "末端亚甲基的证据.png", None),
        (8, homework, "乙酸酯的长程相关.png", None),
        (9, homework, "乙基片段的证据.png", None),
        (11, continuation, "碳氢类型与氢数.png", None),
        (12, continuation, "含氮片段与元素分配.png", None),
        (13, reader, "三段COSY氢链.png", None),
        (14, continuation, "含氧氢链两端的相关.png", None),
        (15, continuation, "骨架甲基与季碳连接.png", None),
        (16, strict, "桥头配对与双键支点.png", None),
        (17, strict, "H桥接两端的比较.png", None),
        (18, referee, "桥头两侧的长程联系.png", None),
        (19, referee, "桥头碳与骨架闭环.png", lambda lines: [s for s in lines if "supxlabel" not in s]),
        (20, referee, "双键连接与价态限制.png", None),
        (35, continuation, "H1与H15的NOESY.png", None),
        (42, "publication_figures_v015b.py", "相邻CH的主裂分.png", None),
        (44, reader, "含氧氢空间相关与构型.png", None),
    ]
    for number, filename, suffix, edit in recipes:
        if number in requested:
            figure_recipe(filename, suffix, number, scope, edit)

    # The bridge plots use the original, atom-labelled 3D model and verified edges.
    bridge_file = "ring_stereo_bridge_v023.py"
    base = project / "解谱作业_正推稿"
    coordinates = json.loads((base / "NOE立体配图_v011/模型基准.json").read_text(encoding="utf-8"))
    graph = json.loads((data / "后续正推核验/完整连接与价态核验.json").read_text(encoding="utf-8"))
    xyz = np.array([atom["xyz"] for atom in coordinates["atoms"]])
    lookup = {atom["label"]: i for i, atom in enumerate(coordinates["atoms"])}
    physical_edges = {frozenset(edge) for edge in graph["edges"]}
    bridge_scope = dict(plt=plt, np=np, math=math, Circle=Circle, to_rgb=to_rgb, xyz=xyz, lookup=lookup,
                        PATH_COLORS=["#256d9a", "#408574", "#8a61a2"], INK="#253a4a")
    functions(bridge_file, ["index", "label", "camera", "choose_camera", "topo", "spatial"], bridge_scope)
    specs = [
        (24, [10, 7], [[10,5,6,7], [10,9,8,7], [10,20,7]], ["C5–C6", "C9–C8", "C20"]),
        (25, [4, 10], [[4,3,2,1,10], [4,19,"N",20,10], [4,5,10]], ["C3–C2–C1", "C19–N–C20", "C5"]),
        (27, [8, 12], [[8,9,11,12], [8,14,13,12], [8,15,16,12]], ["C9–C11", "C14–C13", "C15–C16"]),
    ]
    for number, ends, paths, legend in specs:
        if number not in requested:
            continue
        assert all(p[0] == ends[0] and p[-1] == ends[1] for p in paths)
        assert all(frozenset((a,b)) in physical_edges for p in paths for a,b in zip(p, p[1:]))
        unit = {"ends": ends, "paths": paths}
        rotation, _ = bridge_scope["choose_camera"](unit)
        fig = plt.figure(figsize=(7.1, 3.6))
        fig.text(.023, .935, "(a)  桥连路径", fontsize=10, color="#253a4a")
        fig.text(.528, .935, "(b)  三维投影", fontsize=10, color="#253a4a")
        for x, label, color in zip((.09, .405, .72), legend, bridge_scope["PATH_COLORS"]):
            fig.add_artist(Line2D([x, x+.037], [.847,.847], transform=fig.transFigure, color=color, lw=1.55))
            fig.text(x+.049, .847, label, color=color, fontsize=9.5, va="center")
        bridge_scope["topo"](fig.add_axes([.006,.07,.48,.70]), unit)
        bridge_scope["spatial"](fig.add_axes([.511,.06,.475,.73]), unit, rotation)
        write_figure(fig, number, bridge_file)

    write_record()


if __name__ == "__main__":
    main()
