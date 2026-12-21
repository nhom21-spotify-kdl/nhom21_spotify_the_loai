"""Mo-dun ve va xuat cac bieu do phan tich the loai am nhac Spotify."""

import logging
from pathlib import Path
from typing import Any

import pandas as pd
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.patches import Patch

from .cau_hinh import doc_cau_hinh
from .lop_co_so import LoiCauHinhError, LoiDuLieuSpotify
from .phan_tich import BoPhanTichTheLoai

logger = logging.getLogger(__name__)

MAU_CAO = "#C84B72"
MAU_GIUA = "#F29BB2"
MAU_THAP = "#F8D5DE"
MAU_MOC = ("#A6CEE3", "#1F5F99")
MAU_HOP = ("#B7E4C7", "#2D7A4F")


def _so_viet(so: int) -> str:
    """Dinh dang so nguyen theo kieu Viet Nam, dau cham ngan cach hang nghin."""
    return f"{so:,}".replace(",", ".")


class BoVeBieuDoSpotify:
    """Tao va luu cac bieu do truc quan hoa ket qua phan tich Spotify."""

    TEN_TEP_MAC_DINH = {
        "pho_bien_theo_the_loai": "h1_pho_bien_theo_the_loai.png",
        "thoi_luong_hai_giai_doan": "h2_thoi_luong_hai_giai_doan.png",
        "phan_phoi_hai_moc": "h3_phan_phoi_hai_moc.png",
        "thoi_luong_theo_thap_ky": "h4_thoi_luong_theo_thap_ky.png",
    }

    def __init__(
        self,
        bo_phan_tich: BoPhanTichTheLoai,
        dpi: int = 150,
        ten_tep: dict[str, str] | None = None,
        thang_diem: tuple[float, float] = (0.0, 100.0),
    ) -> None:
        """Khoi tao bo ve bieu do tu doi tuong phan tich da kiem tra du lieu.

        Tham so:
            bo_phan_tich: doi tuong BoPhanTichTheLoai da loc va tong hop du lieu.
            dpi: do phan giai anh PNG xuat ra (mac dinh 150).
            ten_tep: ten tep cho tung bieu do; khoa thieu thi dung TEN_TEP_MAC_DINH.
            thang_diem: mien gia tri cua diem pho bien, dung lam gioi han truc.

        Ngoai le:
            LoiCauHinhError: khi dpi <= 0 hoac thang_diem khong hop le.
        """
        if int(dpi) <= 0:
            raise LoiCauHinhError(f"Gia tri dpi phai lon hon 0 (nhan {dpi}).")
        if thang_diem[0] >= thang_diem[1]:
            raise LoiCauHinhError(f"Thang diem khong hop le: {thang_diem}.")
        self._bo = bo_phan_tich
        self._dpi = int(dpi)
        self._ten_tep = {**self.TEN_TEP_MAC_DINH, **(ten_tep or {})}
        self._thang_diem = (float(thang_diem[0]), float(thang_diem[1]))

    def __repr__(self) -> str:
        """Tra ve bieu dien chuoi cua bo ve bieu do.

        Tra ve:
            Chuoi gom dpi va so bieu do se ve.
        """
        return f"BoVeBieuDoSpotify(dpi={self._dpi}, so_hinh={len(self._ten_tep)})"

    @classmethod
    def tu_cau_hinh(
        cls, bo_phan_tich: BoPhanTichTheLoai, cau_hinh: dict[str, Any]
    ) -> "BoVeBieuDoSpotify":
        """Tao bo ve bieu do voi dpi, ten tep va thang diem lay tu cau hinh.

        Tham so:
            bo_phan_tich: doi tuong BoPhanTichTheLoai da loc va tong hop du lieu.
            cau_hinh: tu dien doc tu cau_hinh.yaml.

        Tra ve:
            Doi tuong BoVeBieuDoSpotify da thiet lap.

        Ngoai le:
            LoiCauHinhError: khi thieu muc bieu_do.dpi hoac gia tri khong hop le.
        """
        try:
            dpi = int(cau_hinh["bieu_do"]["dpi"])
        except (KeyError, TypeError, ValueError) as loi:
            raise LoiCauHinhError("Cau hinh thieu hoac sai 'bieu_do.dpi'.") from loi
        gioi_han = cau_hinh.get("gioi_han_popularity", [0, 100])
        return cls(
            bo_phan_tich,
            dpi=dpi,
            ten_tep=cau_hinh["bieu_do"].get("ten_tep"),
            thang_diem=(float(gioi_han[0]), float(gioi_han[1])),
        )

    @staticmethod
    def _nhan_moc(moc: list[int]) -> str:
        """Tao nhan 'nam' hoac 'nam_dau-nam_cuoi' cho mot moc thoi gian."""
        return str(moc[0]) if moc[0] == moc[1] else f"{moc[0]}-{moc[1]}"

    def _nhom_ve_hai_moc(self) -> tuple[list[str], bool]:
        """Chon nhom de ve so sanh hai moc: uu tien nhom cao/thap nhat co du hai moc.

        Neu nhom cao/thap nhat khong co du lieu o ca hai moc thi dung moi nhom co du
        hai moc. Tra ve (danh sach nhom, co phai nhom cao/thap nhat hay khong).
        """
        co_hai_moc = list(self._bo.bang_bien_dong["the_loai_chinh"])
        cao_thap = list(dict.fromkeys([*self._bo.nhom_cao_nhat, *self._bo.nhom_thap_nhat]))
        nhom = [n for n in cao_thap if n in co_hai_moc]
        if nhom:
            return nhom, True
        logger.warning(
            "Nhom cao/thap nhat %s khong co du lieu o ca hai moc; ve cac nhom con lai.",
            cao_thap,
        )
        return co_hai_moc, False

    def _luu(self, fig: Figure, thu_muc_ra: Path, khoa: str) -> Path:
        """Can le va luu hinh vao thu muc dich theo ten tep cua khoa."""
        tep_ra = thu_muc_ra / self._ten_tep[khoa]
        fig.savefig(tep_ra, dpi=self._dpi, bbox_inches="tight")
        return tep_ra

    @staticmethod
    def _ghi_khong_du_du_lieu(ax: Axes, tieu_de: str) -> None:
        """Ve thong bao khong du du lieu len truc thay cho bieu do."""
        ax.set_title(tieu_de, fontweight="bold", pad=15)
        ax.text(
            0.5, 0.5, "Không đủ dữ liệu ở cả hai mốc thời gian để so sánh",
            ha="center", va="center", transform=ax.transAxes,
        )
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.set_xticks([])
        ax.set_yticks([])

    def ve_pho_bien_theo_the_loai(self, thu_muc_ra: Path) -> Path:
        """Ve bieu do cot ngang so sanh diem pho bien trung vi giua cac nhom the loai.

        Tham so:
            thu_muc_ra: thu muc dich de luu tep PNG.

        Tra ve:
            Duong dan tep PNG da luu.
        """
        tong_hop = self._bo.bang_the_loai.sort_values(
            by=["trung_vi_do_pho_bien", "the_loai_chinh"],
            ascending=[True, False],
        ).reset_index(drop=True)

        diem_cao = float(tong_hop["trung_vi_do_pho_bien"].max())
        diem_thap = float(tong_hop["trung_vi_do_pho_bien"].min())
        mau_sac = [
            MAU_CAO if diem == diem_cao else MAU_THAP if diem == diem_thap else MAU_GIUA
            for diem in tong_hop["trung_vi_do_pho_bien"]
        ]

        # Dung Figure truc tiep (khong dung plt.show()) de chay an toan khong can giao dien
        fig = Figure(figsize=(10.5, 5.2))
        ax = fig.subplots()
        fig.subplots_adjust(left=0.22, right=0.95, top=0.88, bottom=0.15)
        cac_thanh = ax.barh(
            tong_hop["the_loai_chinh"],
            tong_hop["trung_vi_do_pho_bien"],
            color=mau_sac,
            edgecolor="none",
        )
        nam_bd, nam_kt = self._bo.khoang_nam
        diem_min, diem_max = self._thang_diem
        # Giu truc bat dau tu gia tri nho nhat cua thang diem (0) va het thang diem
        ax.set_xlim(left=diem_min, right=diem_max + 12)
        ax.set_xlabel(
            f"Điểm phổ biến trung vị (thang điểm {diem_min:.0f}–{diem_max:.0f})",
            fontsize=9.5,
            labelpad=8,
        )
        ax.set_ylabel("Nhóm thể loại âm nhạc", fontsize=9.5, labelpad=8)
        ax.set_title(
            f"Độ phổ biến trung vị theo nhóm thể loại ({nam_bd}–{nam_kt})",
            fontweight="bold",
            fontsize=11,
            pad=14,
        )
        ax.legend(
            handles=[
                Patch(color=MAU_CAO, label="Cao nhất"),
                Patch(color=MAU_GIUA, label="Các nhóm còn lại"),
                Patch(color=MAU_THAP, label="Thấp nhất (đồng hạng nếu bằng điểm)"),
            ],
            loc="lower right",
            fontsize=8.5,
            frameon=False,
        )
        ax.grid(axis="x", linestyle="--", alpha=0.35)
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.tick_params(axis="both", which="both", length=0)

        nguong_trong = diem_min + 0.82 * (diem_max - diem_min)
        for vi_tri, thanh in enumerate(cac_thanh):
            gia_tri = thanh.get_width()
            nhan_chu = (
                f"{gia_tri:.1f} (n={_so_viet(int(tong_hop.loc[vi_tri, 'so_bai_hat']))})"
            )
            # Thanh qua dai thi dat nhan ben trong de khong tran khoi truc
            ben_trong = gia_tri > nguong_trong
            ax.text(
                gia_tri - 1.2 if ben_trong else gia_tri + 1.2,
                thanh.get_y() + thanh.get_height() / 2,
                nhan_chu,
                va="center",
                ha="right" if ben_trong else "left",
                color="white" if ben_trong else "#1A1A1A",
                fontsize=8.5,
            )
        return self._luu(fig, thu_muc_ra, "pho_bien_theo_the_loai")

    def ve_thoi_luong_hai_giai_doan(self, thu_muc_ra: Path) -> Path:
        """Ve bieu do cot ghep so sanh thoi luong trung vi cua tung nhom giua hai moc.

        Tham so:
            thu_muc_ra: thu muc dich de luu tep PNG.

        Tra ve:
            Duong dan tep PNG da luu.
        """
        fig = Figure(figsize=(9.2, 5.4))
        ax = fig.subplots()
        fig.subplots_adjust(top=0.88, bottom=0.15)
        tieu_de = "Thay đổi thời lượng trung vị giữa hai giai đoạn"
        nhom_chon, la_cao_thap = self._nhom_ve_hai_moc()
        if not nhom_chon:
            self._ghi_khong_du_du_lieu(ax, tieu_de)
            return self._luu(fig, thu_muc_ra, "thoi_luong_hai_giai_doan")

        bien_dong = self._bo.bang_bien_dong.set_index("the_loai_chinh")
        moc_cu, moc_moi = self._bo.moc_thoi_gian
        do_rong = 0.32
        vi_tri = list(range(len(nhom_chon)))
        gia_tri_max = float(
            bien_dong.loc[nhom_chon, ["trung_vi_moc_dau", "trung_vi_moc_cuoi"]].max().max()
        )
        for j, (cot, moc) in enumerate(
            (("trung_vi_moc_dau", moc_cu), ("trung_vi_moc_cuoi", moc_moi))
        ):
            gia_tri = [float(bien_dong.loc[n, cot]) for n in nhom_chon]
            cac_cot = ax.bar(
                [x + (j - 0.5) * do_rong for x in vi_tri],
                gia_tri,
                width=do_rong,
                color=MAU_MOC[j],
                edgecolor="none",
                label=f"Giai đoạn {self._nhan_moc(moc)}",
            )
            for cot_ve in cac_cot:
                ax.text(
                    cot_ve.get_x() + cot_ve.get_width() / 2,
                    cot_ve.get_height() + gia_tri_max * 0.02,
                    f"{cot_ve.get_height():.2f}",
                    ha="center",
                    va="bottom",
                    fontsize=8.5,
                    color="#1A1A1A",
                )

        ax.set_ylim(bottom=0, top=gia_tri_max * 1.25)
        ax.set_xticks(vi_tri)
        ax.set_xticklabels(
            [f"{n}\n({bien_dong.loc[n, 'phan_tram_thay_doi']:+.2f}%)" for n in nhom_chon],
            fontsize=9,
        )
        ax.set_xlabel(
            "Nhóm thể loại (phổ biến nhất và ít phổ biến nhất)"
            if la_cao_thap
            else "Nhóm thể loại có dữ liệu ở cả hai mốc",
            fontsize=9.5,
            labelpad=8,
        )
        ax.set_ylabel("Thời lượng trung vị (phút)", fontsize=9.5, labelpad=8)
        ax.set_title(tieu_de, fontweight="bold", fontsize=11, pad=14)
        ax.legend(loc="upper right", fontsize=9, frameon=False)
        ax.grid(axis="y", linestyle="--", alpha=0.35)
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.tick_params(axis="both", which="both", length=0)
        return self._luu(fig, thu_muc_ra, "thoi_luong_hai_giai_doan")

    def ve_phan_phoi_hai_moc(self, thu_muc_ra: Path) -> Path:
        """Ve bieu do hop phan phoi thoi luong (phut) cua tung nhom o hai moc.

        Tham so:
            thu_muc_ra: thu muc dich de luu tep PNG.

        Tra ve:
            Duong dan tep PNG da luu.
        """
        fig = Figure(figsize=(9.5, 5.4))
        ax = fig.subplots()
        fig.subplots_adjust(top=0.88, bottom=0.15)
        tieu_de = "Phân phối thời lượng bài hát giữa hai mốc"
        nhom_chon, la_cao_thap = self._nhom_ve_hai_moc()
        if not nhom_chon:
            self._ghi_khong_du_du_lieu(ax, tieu_de)
            return self._luu(fig, thu_muc_ra, "phan_phoi_hai_moc")

        df_hai_moc = self._bo.phan_phoi_hai_moc
        moc_cu, moc_moi = self._bo.moc_thoi_gian
        cac_moc = [self._nhan_moc(moc_cu), self._nhan_moc(moc_moi)]

        du_lieu, vi_tri, mau, vi_tri_nhom, nhan_nhom = [], [], [], [], []
        for i, nhom in enumerate(nhom_chon):
            df_nhom = df_hai_moc[df_hai_moc["the_loai_chinh"] == nhom]
            theo_moc = [
                df_nhom.loc[df_nhom["moc"] == nhan, "thoi_luong_phut"].tolist()
                for nhan in cac_moc
            ]
            co_so = 3 * i + 1
            for j, ds in enumerate(theo_moc):
                du_lieu.append(ds)
                vi_tri.append(co_so + j)
                mau.append(MAU_HOP[j])
            vi_tri_nhom.append(co_so + 0.5)
            nhan_nhom.append(
                f"{nhom}\n(n={_so_viet(len(theo_moc[0]))} | {_so_viet(len(theo_moc[1]))})"
            )

        hop = ax.boxplot(
            du_lieu,
            positions=vi_tri,
            widths=0.75,
            patch_artist=True,
            showfliers=False,
            boxprops=dict(linewidth=0.8, edgecolor="#2D5A3A"),
            whiskerprops=dict(linewidth=0.8, color="#2D5A3A"),
            capprops=dict(linewidth=0.8, color="#2D5A3A"),
            medianprops=dict(linewidth=1.2, color="#E65100"),
        )
        for hinh_hop, mau_hop in zip(hop["boxes"], mau):
            hinh_hop.set_facecolor(mau_hop)
        for duong_tv in hop["medians"]:
            xdata = duong_tv.get_xdata()
            y_val = float(duong_tv.get_ydata()[0])
            x_center = sum(xdata) / len(xdata)
            ax.text(
                x_center,
                y_val + 0.04,
                f"{y_val:.2f}",
                ha="center",
                va="bottom",
                fontsize=8.5,
                color="#1A1A1A",
            )
        ax.set_xticks(vi_tri_nhom)
        ax.set_xticklabels(nhan_nhom, fontsize=9)
        # Chua cho nhan trung vi ben phai hop cuoi cung
        ax.set_xlim(left=min(vi_tri) - 0.9, right=max(vi_tri) + 0.9)
        _, y_tren = ax.get_ylim()
        ax.set_ylim(bottom=0, top=y_tren * 1.15)
        ax.set_xlabel(
            ("Nhóm phổ biến nhất và ít phổ biến nhất" if la_cao_thap else "Nhóm thể loại")
            + " (n = số bài ở mốc đầu | mốc cuối; không vẽ giá trị ngoại lệ)",
            fontsize=9.5,
            labelpad=8,
        )
        ax.set_ylabel("Thời lượng bài hát (phút)", fontsize=9.5, labelpad=8)
        ax.set_title(tieu_de, fontweight="bold", fontsize=11, pad=14)
        ax.legend(
            handles=[
                Patch(color=MAU_HOP[j], label=f"Giai đoạn {nhan}")
                for j, nhan in enumerate(cac_moc)
            ],
            loc="upper right",
            fontsize=9,
            frameon=False,
        )
        ax.grid(axis="y", linestyle="--", alpha=0.35)
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.tick_params(axis="both", which="both", length=0)
        return self._luu(fig, thu_muc_ra, "phan_phoi_hai_moc")

    def ve_thoi_luong_theo_thap_ky(self, thu_muc_ra: Path) -> Path:
        """Ve bieu do duong thoi luong trung vi theo thap ky cua tung nhom the loai.

        Tham so:
            thu_muc_ra: thu muc dich de luu tep PNG.

        Tra ve:
            Duong dan tep PNG da luu.
        """
        bang = self._bo.bang_thap_ky
        cao_thap = set(self._bo.nhom_cao_nhat) | set(self._bo.nhom_thap_nhat)
        fig = Figure(figsize=(9.5, 5.4))
        ax = fig.subplots()
        fig.subplots_adjust(top=0.88, bottom=0.15)
        for nhom, du_lieu in bang.groupby("the_loai_chinh", sort=True):
            noi_bat = nhom in cao_thap
            ax.plot(
                du_lieu["thap_ky"],
                du_lieu["trung_vi_thoi_luong_phut"],
                marker="o",
                linewidth=2.4 if noi_bat else 1.2,
                alpha=1.0 if noi_bat else 0.55,
                label=f"{nhom}{' (cao/thấp nhất)' if noi_bat else ''}",
            )
        cac_thap_ky = sorted(bang["thap_ky"].unique())
        ax.set_xticks(cac_thap_ky)
        ax.set_xticklabels([f"{int(t)}s" for t in cac_thap_ky], fontsize=9)
        ax.set_ylim(bottom=0, top=float(bang["trung_vi_thoi_luong_phut"].max()) * 1.2)
        ax.set_xlabel(
            "Thập kỷ phát hành (thập kỷ cuối cùng có thể chỉ gồm một năm)",
            fontsize=9.5,
            labelpad=8,
        )
        ax.set_ylabel("Thời lượng trung vị (phút)", fontsize=9.5, labelpad=8)
        ax.set_title(
            "Thời lượng trung vị theo thập kỷ của các nhóm thể loại",
            fontweight="bold",
            fontsize=11,
            pad=14,
        )
        ax.legend(loc="lower left", fontsize=8.5, ncol=2, frameon=False)
        ax.grid(axis="y", linestyle="--", alpha=0.35)
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.tick_params(axis="both", which="both", length=0)
        return self._luu(fig, thu_muc_ra, "thoi_luong_theo_thap_ky")

    def ve_tat_ca(self, thu_muc_ra: str | Path) -> list[Path]:
        """Ve va luu tat ca bieu do vao thu muc dich.

        Tham so:
            thu_muc_ra: duong dan thu muc luu cac tep hinh anh.

        Tra ve:
            Danh sach duong dan cac tep PNG da tao.

        Ngoai le:
            LoiDuLieuSpotify: khi du lieu dau vao rong hoac khong hop le.
        """
        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)
        if self._bo.bang_the_loai.empty:
            raise LoiDuLieuSpotify("Khong co nhom the loai nao de ve bieu do.")
        return [
            self.ve_pho_bien_theo_the_loai(thu_muc),
            self.ve_thoi_luong_hai_giai_doan(thu_muc),
            self.ve_phan_phoi_hai_moc(thu_muc),
            self.ve_thoi_luong_theo_thap_ky(thu_muc),
        ]


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Lop vo mong: ve cac bieu do ket qua tu du lieu sach va luu vao thu_muc_ra.

    Tham so:
        df: bang du lieu da lam sach.
        thu_muc_ra: duong dan thu muc luu bieu do PNG.

    Tra ve:
        Danh sach duong dan cac tep PNG da duoc tao.

    Ngoai le:
        LoiCauHinhError: khi cau hinh thieu khoa hoac khong hop le.
        LoiDuLieuSpotify: khi bang du lieu rong hoac khong hop le.
        ThieuCotError: khi thieu cot bat buoc.
    """
    cau_hinh = doc_cau_hinh()
    bo_ve = BoVeBieuDoSpotify.tu_cau_hinh(BoPhanTichTheLoai(df, cau_hinh), cau_hinh)
    return bo_ve.ve_tat_ca(thu_muc_ra)