import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

OUT = "outputs/figures_bao_cao"
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"figure.dpi": 110, "axes.grid": True, "grid.alpha": 0.25,
                     "axes.spines.top": False, "axes.spines.right": False})
BLUE, ORANGE, GREEN = "#1f5fbf", "#e08a00", "#2a9d6f"
C23, C24, C25 = "#2a5d8f", "#2a9d6f", "#e07b1a"


COT = ["toan", "ngu_van", "ngoai_ngu", "vat_li", "hoa_hoc", "sinh_hoc", "lich_su", "dia_li", "gdcd"]
TEN = ["Toán", "Ngữ văn", "Ngoại ngữ", "Vật lí", "Hóa học", "Sinh học", "Lịch sử", "Địa lí", "Giáo dục công dân"]


def doc_file(ten_file, **kw):
    if not os.path.exists(ten_file):
        raise SystemExit("Không thấy file " + ten_file + " cạnh file code")
    return pd.read_csv(ten_file, **kw)


print("Đang đọc dữ liệu...")
d23 = doc_file("original.csv", dtype={"Student ID": str}).set_axis(["sbd"] + COT + ["ma_ngoai_ngu"], axis=1)
d24 = doc_file("diem_thi_thpt_2024.csv", dtype={"sbd": str})
f25 = "dataset_diem_thi_thpt_2025.csv"
if not os.path.exists(f25):
    f25 = "dataset_diem_thi_thpt_2025.txt"
d25 = doc_file(f25, dtype={"sbd": str, "ma_tinh": str}, low_memory=False)
DATA = {2023: d23, 2024: d24, 2025: d25}
for nam, d in DATA.items():
    d["tinh"] = d["sbd"].str[:2]
    d["anh"] = d["ngoai_ngu"].where(d["ma_ngoai_ngu"] == "N1")
    if "tieng_anh" in d.columns:
        d["anh"] = d["tieng_anh"].fillna(d["anh"])
    print(nam, ":", len(d), "hồ sơ")
TEN_TINH = d25.drop_duplicates("ma_tinh").set_index("ma_tinh")["ten_tinh"].to_dict()

MON8 = ["toan", "ngu_van", "vat_li", "hoa_hoc", "sinh_hoc", "lich_su", "dia_li", "anh"]
TEN8 = ["Toán", "Ngữ văn", "Vật lý", "Hóa học", "Sinh học", "Lịch sử", "Địa lý", "Tiếng Anh"]


def co_it_nhat_1_diem(d):
    cot = [c for c in COT + ["anh", "gdktpl", "tin_hoc", "cong_nghe"] if c in d.columns]
    return d[cot].notna().any(axis=1)


def save(fig, name):
    fig.tight_layout()
    p = os.path.join(OUT, name)
    fig.savefig(p, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("Đã lưu:", p)


def thieu_2023():
    mon = TEN
    cnt = d23[COT].isna().sum().tolist()
    pct = [c / len(d23) * 100 for c in cnt]
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.barh(mon, pct, color="#1f77b4")
    ax.invert_yaxis()
    for i, (p, c) in enumerate(zip(pct, cnt)):
        ax.text(p + 0.8, i, f"{p:.3f}%  ({c:,})".replace(",", "."), va="center", fontsize=7)
    ax.set_xlim(0, 78)
    ax.set_xlabel("Tỷ lệ thiếu (%)")
    ax.set_title("Tỷ lệ dữ liệu thiếu theo môn học – THPT 2023", fontsize=9)
    fig.text(0.01, 0.0, "Tỷ lệ tính trên 1.022.060 dòng; số lượng là số ô thiếu theo môn.", fontsize=6, color="gray")
    save(fig, "Tyle_thieu_2023.png")


def hinh_2_1():
    nhan = ["Có điểm nhóm tự nhiên,\nkhông có nhóm xã hội", "Có điểm nhóm xã hội,\nkhông có nhóm tự nhiên",
            "Không có điểm\ncả hai nhóm"]
    tu_nhien = d23[["vat_li", "hoa_hoc", "sinh_hoc"]].notna().any(axis=1)
    xa_hoi = d23[["lich_su", "dia_li", "gdcd"]].notna().any(axis=1)
    v = [int((tu_nhien & ~xa_hoi).sum()), int((xa_hoi & ~tu_nhien).sum()), int((~tu_nhien & ~xa_hoi).sum())]
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.bar(nhan, v, color=["#1f5fbf", "#e08a00", "#8896b3"], width=0.6)
    for i, x in enumerate(v):
        ax.text(i, x + 8000, f"{x:,}".replace(",", "."), ha="center", fontsize=9)
    ax.set_title("Cấu trúc nhóm môn của thí sinh năm 2023")
    ax.set_ylim(0, 800000)
    fig.text(0.01, 0.0, "Không có hồ sơ nào có điểm ở cả hai nhóm (tổng 1.022.060 hồ sơ).", fontsize=6, color="gray")
    save(fig, "Hinh_2_1_cau_truc_nhom_mon_2023.png")


def hinh_2_2():
    m23 = TEN[:8] + ["GDCD"]
    p23 = (d23[COT].isna().mean() * 100).tolist()
    m25 = TEN[:8] + ["GDKT&PL", "Tin học", "Công nghệ"]
    p25 = (d25[COT[:8] + ["gdktpl", "tin_hoc", "cong_nghe"]].isna().mean() * 100).tolist()
    fig, axes = plt.subplots(1, 2, figsize=(12, 5), sharex=True)
    for ax, m, p, c, t in zip(axes, [m23, m25], [p23, p25], ["#7f8fa9", "#1f5fbf"], ["Năm 2023", "Năm 2025"]):
        ax.barh(m, p, color=c)
        ax.invert_yaxis()
        for i, x in enumerate(p):
            ax.text(x + 1, i, f"{x:.1f}%".replace(".", ","), va="center", fontsize=7)
        ax.set_title(t, fontsize=9)
        ax.set_xlim(0, 112)
        ax.set_xlabel("Tỷ lệ thiếu điểm (%)")
    fig.suptitle("Tỷ lệ thiếu điểm theo môn năm 2023 và 2025", fontsize=9, x=0.02, ha="left")
    save(fig, "Hinh_2_2_ty_le_thieu_2023_2025.png")


def co_ngoai_le(cach):
    x = d23[COT]
    if cach == "iqr":
        q1, q3 = x.quantile(0.25), x.quantile(0.75)
        return (x < q1 - 1.5 * (q3 - q1)) | (x > q3 + 1.5 * (q3 - q1))
    return ((x - x.mean()) / x.std()).abs() > 3


def hinh_2_3():
    mon = ["Toán", "Ngữ văn", "Ngoại ngữ", "Vật lý", "Hóa học", "Sinh học", "Lịch sử", "Địa lý", "GDCD"]
    so_diem = d23[COT].notna().sum()
    co_iqr, co_z = co_ngoai_le("iqr").sum(), co_ngoai_le("z").sum()
    iqr = [(co_iqr[c] / so_diem[c] * 100, int(co_iqr[c])) for c in COT]
    z = [(co_z[c] / so_diem[c] * 100, int(co_z[c])) for c in COT]
    y = np.arange(len(mon)); h = 0.38
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.barh(y - h / 2, [a for a, _ in iqr], h, color="#2a6496", label="IQR: ngoài khoảng [Q1 − 1,5×IQR; Q3 + 1,5×IQR]")
    ax.barh(y + h / 2, [a for a, _ in z], h, color="#c0651c", label="Z-score: |Z| > 3")
    for i in range(len(mon)):
        ax.text(iqr[i][0] + 0.03, i - h / 2, f"{iqr[i][0]:.3f}% ({iqr[i][1]:,})".replace(",", "."), va="center", fontsize=7, color="#2a6496")
        ax.text(z[i][0] + 0.03, i + h / 2, f"{z[i][0]:.3f}% ({z[i][1]:,})".replace(",", "."), va="center", fontsize=7, color="#c0651c")
    ax.set_yticks(y, mon); ax.invert_yaxis()
    ax.set_xlim(0, 2.5)
    ax.set_xlabel("Tỷ lệ điểm bị gắn cờ trong số điểm quan sát của từng môn (%)")
    ax.set_ylabel("Môn học")
    ax.set_title("So sánh ngoại lệ giữa IQR và Z-score", fontweight="bold")
    ax.legend(fontsize=7, loc="upper left", frameon=False)
    fig.text(0.01, 0.0, "Hai phương pháp có thể đánh dấu cùng một điểm; không cộng hai thanh để tính tổng.", fontsize=6, color="gray")
    save(fig, "Hinh_2_3_IQR_vs_Zscore.png")


def hinh_2_4():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), gridspec_kw={"width_ratios": [1, 1.2]})
    so_iqr = int(co_ngoai_le("iqr").any(axis=1).sum())
    so_z = int(co_ngoai_le("z").any(axis=1).sum())
    a = axes[0]
    a.bar(["Thí sinh gắn cờ\nIQR", "Thí sinh gắn cờ\nZ-score"], [so_iqr, so_z], color=[BLUE, ORANGE], width=0.75)
    for i, x in enumerate([so_iqr, so_z]):
        a.text(i, x + 500, f"{x:,}".replace(",", "."), ha="center", fontsize=8)
    a.set_ylim(0, 35000); a.set_title("Năm 2023: theo phương pháp phát hiện", fontsize=9)
    b = axes[1]
    v = [43642, 49786, 38640]
    b.bar(["2023", "2024", "2025"], v, color=["#7f8fa9", "#a8b8cf", BLUE], width=0.75)
    for i, x in enumerate(v):
        b.text(i, x + 500, f"{x:,}".replace(",", "."), ha="center", fontsize=8)
    b.set_ylim(0, 52000); b.set_title("Phân tích theo tỉnh × môn: thí sinh có ≥1 điểm bị gắn cờ", fontsize=9)
    fig.suptitle("Số thí sinh bị gắn cờ ngoại lệ", fontsize=9, x=0.02, ha="left")
    fig.text(0.01, 0.0, "Hai bảng thuộc hai quy trình khác nhau nên không so sánh trực tiếp. Cờ ngoại lệ không đồng nghĩa với gian lận.", fontsize=6, color="gray")
    save(fig, "Hinh_2_4_so_thi_sinh_bi_co.png")


def hinh_tb_3_nam():
    mon = ["Toán", "Ngữ văn", "Vật lý", "Hóa học", "Sinh học", "Lịch sử", "Địa lý", "Tiếng Anh (N1)"]
    tb = {nam: d[MON8].mean().tolist() for nam, d in DATA.items()}
    y = np.arange(len(mon))
    arr = np.array(list(tb.values()))
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.hlines(y, arr.min(0), arr.max(0), color="#8aa0b5", lw=1.5, zorder=1)
    for (yr, v), c in zip(tb.items(), [C23, C24, C25]):
        ax.scatter(v, y, color=c, s=40, label=str(yr), zorder=2)
    ax.set_yticks(y, mon)
    ax.set_xlabel("Điểm trung bình")
    ax.set_title("Trung bình theo môn: ba đoàn hệ 2023, 2024, 2025")
    ax.legend(title="Năm", loc="upper left", fontsize=8)
    save(fig, "Hinh_1_trung_binh_3_nam.png")


def tinh_37_cap():
    bang = {}
    for nam, d in DATA.items():
        d = d[co_it_nhat_1_diem(d)]
        nhom = d.groupby("tinh")
        n = nhom[MON8].count()
        tb = nhom[MON8].mean()
        duoi5 = (d[MON8] < 5).groupby(d["tinh"]).sum() / n * 100
        tham_gia = n.div(nhom.size(), axis=0) * 100
        tb_qg = d[MON8].mean()
        duoi5_qg = (d[MON8] < 5).sum() / d[MON8].count() * 100
        dat = (n >= 100) & (tham_gia >= 70) & (tb <= tb_qg - 0.5) & (duoi5 >= duoi5_qg + 10)
        bang[nam] = (dat, duoi5)
    chon = bang[2023][0] & bang[2024][0]
    ket_qua = []
    for tinh in chon.index:
        for mon, ten in zip(MON8, TEN8):
            if chon.loc[tinh, mon]:
                ket_qua.append((TEN_TINH.get(tinh, tinh), ten,
                                *[bang[nam][1].loc[tinh, mon] for nam in (2023, 2024, 2025)]))
    print("Số cặp tỉnh - môn được chọn:", len(ket_qua))
    return ket_qua


def hinh_heatmap_37():
    PAIRS = tinh_37_cap()
    data = np.array([[p[2], p[3], p[4]] for p in PAIRS])
    lab = [f"{p[0]} – {p[1]}" for p in PAIRS]
    fig, ax = plt.subplots(figsize=(8, 10))
    im = ax.imshow(data, aspect="auto", cmap="viridis", vmin=0, vmax=100)
    ax.set_xticks(range(3), ["2023", "2024", "2025"])
    ax.set_yticks(range(len(lab)), lab, fontsize=7)
    ax.grid(False)
    cb = fig.colorbar(im, ax=ax); cb.set_label("Tỷ lệ dưới 5 (%)")
    ax.set_title(f"Tỷ lệ bài dưới 5 ở {len(PAIRS)} cặp tỉnh–môn được sàng lọc")
    save(fig, "Hinh_3_heatmap_37_cap_tinh_mon.png")


def hinh_vung_mien():
    nam = [2023, 2024, 2025]
    tay_bac = ["07", "62", "14", "23", "08", "13"]
    dbsh = ["01", "03", "16", "17", "19", "21", "22", "24", "25", "26", "27"]

    def chenh(mon):
        return [d[d["tinh"].isin(dbsh)][mon].mean() - d[d["tinh"].isin(tay_bac)][mon].mean()
                for d in DATA.values()]

    toan, van = chenh("toan"), chenh("ngu_van")
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.plot(nam, toan, marker="o", color="#1f77b4", label="Toán")
    ax.plot(nam, van, marker="o", color="#ff7f0e", label="Ngữ văn")
    ax.set_xticks(nam)
    ax.set_ylabel("ĐBSH trừ Tây Bắc (điểm)")
    ax.set_title("Chênh lệch điểm trung bình giữa ĐBSH và Tây Bắc")
    ax.legend(loc="center right")
    fig.text(0.01, 0.0, "Khoảng cách kết quả thi giữa hai nhóm vùng, không phải ước lượng nhân quả.", fontsize=6, color="gray")
    save(fig, "Hinh_4_chenh_lech_vung_mien.png")


def hinh_to_hop():
    nam = [2023, 2024, 2025]
    mon_th = {"A00": (["toan", "vat_li", "hoa_hoc"], "#1f77b4"), "A01": (["toan", "vat_li", "anh"], "#ff7f0e"),
              "B00": (["toan", "hoa_hoc", "sinh_hoc"], "#2ca02c"), "C00": (["ngu_van", "lich_su", "dia_li"], "#d62728"),
              "C03": (["ngu_van", "toan", "lich_su"], "#9467bd"), "D01": (["ngu_van", "toan", "anh"], "#8c564b")}
    th = {k: ([d[cot].notna().all(axis=1).sum() / co_it_nhat_1_diem(d).sum() * 100 for d in DATA.values()], mau)
          for k, (cot, mau) in mon_th.items()}
    fig, ax = plt.subplots(figsize=(8, 5))
    for k, (v, c) in th.items():
        ax.plot(nam, v, marker="o", color=c, label=k)
    ax.set_xticks(nam)
    ax.set_ylabel("Tỷ lệ hồ sơ trên hồ sơ có điểm (%)")
    ax.set_title("Tỷ lệ hồ sơ có đủ ba điểm ở một số tổ hợp")
    ax.legend(ncol=3, fontsize=8)
    save(fig, "Hinh_5_ty_le_to_hop.png")


MON15 = ["Toán", "Ngữ văn", "Vật lý", "Hóa học", "Sinh học", "Lịch sử", "Địa lý", "GDCD",
         "Anh (N1)", "Nga (N2)", "Pháp (N3)", "Trung (N4)", "Đức (N5)", "Nhật (N6)", "Hàn (N7)"]
def tinh_tuong_quan(cach):
    x = d23[["toan", "ngu_van", "vat_li", "hoa_hoc", "sinh_hoc", "lich_su", "dia_li", "gdcd"]].copy()
    for i in range(1, 8):
        x[f"N{i}"] = d23["ngoai_ngu"].where(d23["ma_ngoai_ngu"] == f"N{i}")
    return x.corr(method=cach, min_periods=30).to_numpy(copy=True)


def hinh_tuong_quan(cach, ten, nhan):
    m = tinh_tuong_quan(cach)
    np.fill_diagonal(m, np.nan)
    fig, ax = plt.subplots(figsize=(8.5, 7.5))
    im = ax.imshow(np.ma.masked_invalid(m), cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_facecolor("#eeeeee")
    ax.set_xticks(range(15), MON15, rotation=45, ha="right", fontsize=7)
    ax.set_yticks(range(15), MON15, fontsize=7)
    ax.grid(False)
    for i in range(15):
        for j in range(15):
            if i == j:
                continue
            v = m[i, j]
            ax.text(j, i, "—" if np.isnan(v) else f"{v:.2f}", ha="center", va="center",
                    fontsize=6, color="#555" if np.isnan(v) else "k")
    cb = fig.colorbar(im, ax=ax, shrink=0.8); cb.set_label(nhan)
    ax.set_title(f"{ten} — 2023\nÔ xám: không ước lượng; đường chéo bỏ qua", fontsize=9)
    save(fig, f"Heatmap_{ten.lower()}_2023.png")


if __name__ == "__main__":
    thieu_2023()
    hinh_2_1()
    hinh_2_2()
    hinh_2_3()
    hinh_2_4()
    hinh_tb_3_nam()
    hinh_heatmap_37()
    hinh_vung_mien()
    hinh_to_hop()
    hinh_tuong_quan("pearson", "Pearson", "pearson_r")
    hinh_tuong_quan("spearman", "Spearman", "spearman_rho")
    print("Xong. Xem thư mục:", OUT)
