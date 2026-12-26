"""Report extrema and local peak positions on the exported real matrices."""

import argparse
import csv
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view


WINDOWS = {
    "04_HSQC": [
        ("D与溶剂同一碳区", (76.45, 77.32), (4.12, 4.26)),
        ("V低场氢", (23.1, 23.95), (2.10, 2.21)),
        ("V高场氢", (23.1, 23.95), (1.29, 1.42)),
        ("F、G含氧合并区", (67.3, 69.6), (3.91, 4.10)),
    ],
    "05_COSY": [
        ("含氧区—N", (3.92, 4.08), (1.615, 1.69)),
        ("含氧区—N镜像", (1.615, 1.69), (3.92, 4.08)),
        ("含氧区—P", (3.92, 4.08), (2.86, 2.96)),
        ("含氧区—P镜像", (2.86, 2.96), (3.92, 4.08)),
        ("含氧区—S", (3.92, 4.08), (1.865, 1.935)),
        ("含氧区—S镜像", (1.865, 1.935), (3.92, 4.08)),
        ("S亚甲基内相关", (1.86, 1.94), (1.00, 1.09)),
        ("V亚甲基内相关", (2.10, 2.20), (1.30, 1.39)),
    ],
    "06_NOESY": [
        ("含氧区—H20", (3.93, 4.09), (3.34, 3.41)),
        ("含氧区—H20镜像", (3.34, 3.41), (3.93, 4.09)),
        ("含氧区—5.13烯氢", (3.93, 4.09), (5.10, 5.16)),
        ("含氧区—5.13烯氢镜像", (5.10, 5.16), (3.93, 4.09)),
        ("含氧区—5.31峰组", (3.93, 4.09), (5.25, 5.34)),
        ("含氧区—5.31峰组镜像", (5.25, 5.34), (3.93, 4.09)),
        ("H1附近—H5", (5.245, 5.34), (1.41, 1.485)),
        ("H1附近—H9", (5.245, 5.34), (1.61, 1.69)),
        ("H15—约1.04", (4.14, 4.23), (1.00, 1.08)),
        ("H15—约2.03", (4.14, 4.23), (1.97, 2.075)),
    ],
    "07_HMBC": [
        ("E氢—桥头区", (49.6, 52.4), (5.252, 5.296)),
        ("S低场氢—桥头区", (49.6, 52.4), (1.865, 1.94)),
        ("S高场氢与乙基重叠—桥头区", (49.6, 52.4), (.998, 1.1)),
        ("H20—V", (22.75, 24.35), (3.34, 3.41)),
        ("H20—桥头区", (49.6, 52.4), (3.34, 3.41)),
        ("5.13烯氢—含氧区", (74.3, 78.4), (5.10, 5.16)),
        ("5.13烯氢—约44 ppm", (43.1, 45.8), (5.10, 5.16)),
        ("5.13烯氢—B", (152.5, 155.5), (5.10, 5.16)),
        ("P氢—B", (152.5, 155.5), (2.865, 2.95)),
        ("P氢—B低碳位移对照", (149.0, 152.0), (2.865, 2.95)),
        ("P氢—B高碳位移对照", (156.0, 159.0), (2.865, 2.95)),
        ("V低场氢—O区", (43.1, 45.8), (2.12, 2.20)),
        ("V高场氢—O区", (43.1, 45.8), (1.31, 1.39)),
        ("V低场氢—K区", (49.6, 52.4), (2.12, 2.20)),
        ("V高场氢—K区", (49.6, 52.4), (1.31, 1.39)),
        ("N氢—含氧CH区", (66.8, 70.1), (1.615, 1.69)),
        ("S低场氢—含氧CH区", (66.8, 70.1), (1.865, 1.94)),
        ("P氢—含氧CH区", (67.3, 70.0), (2.87, 2.94)),
    ],
}


def read_matrix(folder, stem):
    f1 = np.loadtxt(folder / f"{stem}_axis_F1.txt")
    f2 = np.loadtxt(folder / f"{stem}_axis_F2.txt")
    matrix = np.loadtxt(folder / f"{stem}_real_matrix.tsv")
    if matrix.shape != (f1.size, f2.size):
        raise ValueError(f"{stem}: incompatible matrix and axes")
    return f1, f2, matrix


def check_matrix(folder, stem, windows):
    f1, f2, matrix = read_matrix(folder, stem)
    strength = np.abs(matrix)
    neighbors = sliding_window_view(np.pad(strength, 1, mode="edge"), (3, 3))
    locally_maximal = strength == neighbors.max(axis=(-2, -1))
    for label, carbon_or_h, proton in windows:
        inside = (
            (f1[:, None] >= carbon_or_h[0])
            & (f1[:, None] <= carbon_or_h[1])
            & (f2[None, :] >= proton[0])
            & (f2[None, :] <= proton[1])
        )
        indices = np.argwhere(inside & locally_maximal)
        if indices.size:
            rows, cols = indices.T
            indices = indices[np.argsort(strength[rows, cols])[::-1]][:3]
        r, c = np.unravel_index(np.argmax(np.where(inside, strength, -1)), matrix.shape)
        peaks = "; ".join(
            f"{f1[i]:.4f}/{f2[j]:.4f}/{matrix[i,j]:.2f}" for i, j in indices
        )
        yield (
            stem, label, f"{carbon_or_h[0]}–{carbon_or_h[1]}",
            f"{proton[0]}–{proton[1]}", f"{f1[r]:.4f}", f"{f2[c]:.4f}",
            f"{matrix[r,c]:.2f}", "是" if locally_maximal[r,c] else "否",
            peaks, int(inside.sum()),
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export_dir", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    rows = [row for stem, windows in WINDOWS.items()
            for row in check_matrix(args.export_dir, stem, windows)]
    with args.output.open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t")
        writer.writerow([
            "谱", "窗口", "F1范围_ppm", "F2范围_ppm", "绝对最大值F1_ppm",
            "绝对最大值F2_ppm", "有符号强度", "是否也是3×3局部极值",
            "前三局部极值_F1/F2/强度", "窗口点数",
        ])
        writer.writerows(rows)
    axis = np.loadtxt(args.export_dir / "01_1H_axis_F1.txt")
    y = np.loadtxt(args.export_dir / "01_1H_real.txt")
    peaks = np.flatnonzero((y[1:-1] > y[:-2]) & (y[1:-1] > y[2:])) + 1
    for low, high in [(5.248, 5.298), (1.628, 1.674), (2.871, 2.930)]:
        selected = peaks[(axis[peaks] >= low) & (axis[peaks] <= high)]
        print(f"1H {low}-{high}: " + " ".join(f"{axis[i]:.5f}/{y[i]:.0f}" for i in selected))


if __name__ == "__main__":
    main()
