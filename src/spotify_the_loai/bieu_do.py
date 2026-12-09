"""Mo-dun ve va xuat cac bieu do phan tich the loai am nhac Spotify."""

from pathlib import Path
from typing import Any

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from .cau_hinh import doc_cau_hinh  # noqa: E402
from .lop_co_so import LoiCauHinhError, LoiDuLieuSpotify, ThieuCotError  # noqa: E402

COT_BAT_BUOC_BIEU_DO = ["nam_phat_hanh", "the_loai_chinh", "popularity", "duration_ms"]


def _doc_cau_hinh_mac_dinh() -> dict[str, Any]:
    """Doc cau_hinh.yaml qua doc_cau_hinh, du phong neu khong co tep."""
    try:
        return doc_cau_hinh()
    except LoiCauHinhError:
        return {
            "loc_thoi_gian": {
                "nam_bat_dau": 1970,
                "nam_ket_thuc": 2020,
                "moc_qua_khu": [1970, 1979],
                "moc_hien_tai": [2010, 2020],
            },
            "quy_tac_hop_nhat": {"loai_tru_khi_xep_hang": ["Khac"]},
            "bieu_do": {"dpi": 150},
        }


class BoVeBieuDoSpotify:
    """Tao va luu cac bieu do truc quan hoa ket qua phan tich Spotify."""

    def __init__(
        self,
        du_lieu: pd.DataFrame | Any,
        cau_hinh_hoac_dpi: dict[str, Any] | int | None = None,
        dpi: int | None = None,
    ) -> None:
        """Khoi tao bo ve bieu do tu DataFrame sach hoac doi tuong BoPhanTichTheLoai.

        Tham so:
            du_lieu: bang du lieu sach (DataFrame) hoac doi tuong BoPhanTichTheLoai.
            cau_hinh_hoac_dpi: tu dien cau hinh hoac gia tri dpi (int).
            dpi: do phan giai PNG (mac dinh >= 150).

        Ngoai le:
            LoiDuLieuSpotify: khi du lieu rong hoac khong con du lieu hop le.
            ThieuCotError: khi thieu mot trong cac cot bat buoc.
        """
        if isinstance(du_lieu, pd.DataFrame):
            df_nguon = du_lieu
            cau_hinh = (
                cau_hinh_hoac_dpi
                if isinstance(cau_hinh_hoac_dpi, dict)
                else _doc_cau_hinh_mac_dinh()
            )
        else:
            df_nguon = getattr(du_lieu, "_df_loc", getattr(du_lieu, "df", None))
            cau_hinh = getattr(
                du_lieu,
                "_cau_hinh",
                getattr(du_lieu, "cau_hinh", _doc_cau_hinh_mac_dinh()),
            )

        if df_nguon is None or df_nguon.empty:
            raise LoiDuLieuSpotify("Bang du lieu rong, khong the ve bieu do.")

        thieu = [c for c in COT_BAT_BUOC_BIEU_DO if c not in df_nguon.columns]
        if thieu:
            raise ThieuCotError(f"Bang du lieu thieu cot bat buoc: {thieu}")

        if dpi is not None:
            dpi_chon = int(dpi)
        elif isinstance(cau_hinh_hoac_dpi, int):
            dpi_chon = cau_hinh_hoac_dpi
        else:
            dpi_chon = int(cau_hinh.get("bieu_do", {}).get("dpi", 150))

        self.df = df_nguon.copy()
        self.cau_hinh = cau_hinh
        self.dpi = max(150, dpi_chon)
        self._chuan_bi_du_lieu()

    def _chuan_bi_du_lieu(self) -> None:
        """Loc du lieu theo giai doan cau hinh va tinh cot thoi_luong_phut."""
        loc_tg = self.cau_hinh.get("loc_thoi_gian", {})
        nam_bd = int(loc_tg.get("nam_bat_dau", 1970))
        nam_kt = int(loc_tg.get("nam_ket_thuc", 2020))

        self.df["nam_phat_hanh"] = pd.to_numeric(
            self.df["nam_phat_hanh"], errors="coerce"
        )
        self.df["popularity"] = pd.to_numeric(self.df["popularity"], errors="coerce")
        self.df["duration_ms"] = pd.to_numeric(self.df["duration_ms"], errors="coerce")
        self.df = self.df.dropna(subset=COT_BAT_BUOC_BIEU_DO)
        self.df = self.df[self.df["nam_phat_hanh"].between(nam_bd, nam_kt)].copy()
        loai_tru = set(
            self.cau_hinh.get("quy_tac_hop_nhat", {}).get("loai_tru_khi_xep_hang", [])
        )
        if loai_tru:
            self.df = self.df[~self.df["the_loai_chinh"].isin(loai_tru)].copy()

        if self.df.empty:
            raise LoiDuLieuSpotify(
                "Khong con du lieu hop le sau khi loc de ve bieu do."
            )

        self.df["thoi_luong_phut"] = self.df["duration_ms"] / 60000.0

    def ve_pho_bien_theo_the_loai(self, thu_muc_ra: Path) -> Path:
        """Ve bieu do cot ngang so sanh diem pho bien trung vi giua cac nhom the loai.

        Tham so:
            thu_muc_ra: thu muc dich de luu tep PNG.

        Tra ve:
            Duong dan tep PNG da luu.
        """
        tong_hop = (
            self.df.groupby("the_loai_chinh", as_index=False)["popularity"]
            .median()
            .sort_values("popularity", ascending=True)
        )

        mau_sac = ["#9aa0a6"] * len(tong_hop)
        if len(mau_sac) >= 1:
            mau_sac[-1] = "#1db954"
        if len(mau_sac) >= 2:
            mau_sac[0] = "#d93025"

        fig, ax = plt.subplots(figsize=(9, 5))
        bars = ax.barh(
            tong_hop["the_loai_chinh"],
            tong_hop["popularity"],
            color=mau_sac,
            label="Diem pho bien trung vi",
        )
        loc_tg = self.cau_hinh.get("loc_thoi_gian", {})
        nam_bd = int(loc_tg.get("nam_bat_dau", 1970))
        nam_kt = int(loc_tg.get("nam_ket_thuc", 2020))

        ax.set_xlim(left=0, right=max(100.0, float(tong_hop["popularity"].max()) * 1.15))
        ax.set_xlabel("Diem pho bien trung vi (thang diem 0-100)")
        ax.set_ylabel("Nhom the loai am nhac")
        ax.set_title(f"Do pho bien trung vi theo nhom the loai ({nam_bd}-{nam_kt})")
        ax.legend(loc="lower right")
        ax.grid(axis="x", linestyle="--", alpha=0.4)

        for bar in bars:
            gia_tri = bar.get_width()
            ax.text(
                gia_tri + 1.0,
                bar.get_y() + bar.get_height() / 2,
                f"{gia_tri:.1f}",
                va="center",
                fontsize=9,
            )

        tep_ra = thu_muc_ra / "h1_pho_bien_theo_the_loai.png"
        fig.tight_layout()
        fig.savefig(tep_ra, dpi=self.dpi)
        plt.close(fig)
        return tep_ra

    def ve_thoi_luong_hai_giai_doan(self, thu_muc_ra: Path) -> Path:
        """Ve bieu do so sanh thoi luong trung vi giua hai giai doan cua nhom cao/thap nhat.

        Tham so:
            thu_muc_ra: thu muc dich de luu tep PNG.

        Tra ve:
            Duong dan tep PNG da luu.
        """
        loc_tg = self.cau_hinh.get("loc_thoi_gian", {})
        moc_cu = loc_tg.get("moc_qua_khu", [1970, 1979])
        moc_moi = loc_tg.get("moc_hien_tai", [2010, 2020])

        xep_hang = self.df.groupby("the_loai_chinh")["popularity"].median().sort_values()
        nhom_cao = xep_hang.index[-1]
        nhom_chon = [nhom_cao]
        if len(xep_hang) >= 2:
            diem_thap = xep_hang.iloc[0]
            cac_nhom_thap = [
                n for n in xep_hang.index if n != nhom_cao and xep_hang[n] == diem_thap
            ]
            nhom_chon.extend(cac_nhom_thap)

        df_cu = self.df[self.df["nam_phat_hanh"].between(moc_cu[0], moc_cu[1])]
        df_moi = self.df[self.df["nam_phat_hanh"].between(moc_moi[0], moc_moi[1])]

        gia_tri_cu = [
            float(df_cu[df_cu["the_loai_chinh"] == n]["thoi_luong_phut"].median())
            for n in nhom_chon
        ]
        gia_tri_moi = [
            float(df_moi[df_moi["the_loai_chinh"] == n]["thoi_luong_phut"].median())
            for n in nhom_chon
        ]

        vi_tri = list(range(len(nhom_chon)))
        do_rong = 0.35

        fig, ax = plt.subplots(figsize=(8, 5))
        ax.bar(
            [x - do_rong / 2 for x in vi_tri],
            [0.0 if pd.isna(v) else v for v in gia_tri_cu],
            width=do_rong,
            color="#4285f4",
            label=f"Giai doan {moc_cu[0]}-{moc_cu[1]} (phut)",
        )
        ax.bar(
            [x + do_rong / 2 for x in vi_tri],
            [0.0 if pd.isna(v) else v for v in gia_tri_moi],
            width=do_rong,
            color="#1db954",
            label=f"Giai doan {moc_moi[0]}-{moc_moi[1]} (phut)",
        )
        gia_tri_sach = [0.0 if pd.isna(v) else v for v in gia_tri_cu + gia_tri_moi]
        muc_tran = max(gia_tri_sach) * 1.18 if gia_tri_sach else 1.0
        ax.set_ylim(bottom=0, top=max(1.0, muc_tran))
        ax.set_xticks(vi_tri)
        ax.set_xticklabels(nhom_chon)
        ax.set_xlabel("Nhom the loai (cao nhat vs thap nhat)")
        ax.set_ylabel("Thoi luong trung vi (phut)")
        ax.set_title("Thay doi thoi luong trung vi giua hai giai doan", pad=26)
        ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=2, frameon=False)
        ax.grid(axis="y", linestyle="--", alpha=0.4)

        tep_ra = thu_muc_ra / "h2_thoi_luong_hai_giai_doan.png"
        fig.tight_layout()
        fig.savefig(tep_ra, dpi=self.dpi)
        plt.close(fig)
        return tep_ra

    def ve_phan_phoi_hai_moc(self, thu_muc_ra: Path) -> Path:
        """Ve bieu do hop so sanh phan phoi thoi luong (phut) giua hai moc thoi gian.

        Tham so:
            thu_muc_ra: thu muc dich de luu tep PNG.

        Tra ve:
            Duong dan tep PNG da luu.
        """
        loc_tg = self.cau_hinh.get("loc_thoi_gian", {})
        moc_cu = loc_tg.get("moc_qua_khu", [1970, 1979])
        moc_moi = loc_tg.get("moc_hien_tai", [2010, 2020])

        df_cu = self.df[self.df["nam_phat_hanh"].between(moc_cu[0], moc_cu[1])]
        df_moi = self.df[self.df["nam_phat_hanh"].between(moc_moi[0], moc_moi[1])]

        du_lieu_cu = df_cu["thoi_luong_phut"].dropna().tolist() or [0.0]
        du_lieu_moi = df_moi["thoi_luong_phut"].dropna().tolist() or [0.0]
        nhan_moc = [
            f"{moc_cu[0]}-{moc_cu[1]}",
            f"{moc_moi[0]}-{moc_moi[1]}",
        ]

        fig, ax = plt.subplots(figsize=(8, 5))
        hop = ax.boxplot(
            [du_lieu_cu, du_lieu_moi],
            tick_labels=nhan_moc,
            patch_artist=True,
            showfliers=False,
        )
        mau_hop = ["#4285f4", "#1db954"]
        for patch, mau in zip(hop["boxes"], mau_hop):
            patch.set_facecolor(mau)
            patch.set_alpha(0.75)

        ax.set_ylim(bottom=0)
        ax.set_xlabel("Giai doan phat hanh")
        ax.set_ylabel("Thoi luong bai hat (phut)")
        ax.set_title("Phan phoi thoi luong bai hat giua hai moc thoi gian")
        ax.legend(hop["boxes"], nhan_moc, loc="upper right")
        ax.grid(axis="y", linestyle="--", alpha=0.4)

        tep_ra = thu_muc_ra / "h3_phan_phoi_hai_moc.png"
        fig.tight_layout()
        fig.savefig(tep_ra, dpi=self.dpi)
        plt.close(fig)
        return tep_ra

    def xuat_tat_ca(self, thu_muc_ra: str | Path) -> list[Path]:
        """Ve va luu tat ca bieu do vao thu muc dich.

        Tham so:
            thu_muc_ra: duong dan thu muc luu cac tep hinh anh.

        Tra ve:
            Danh sach duong dan cac tep PNG da tao.
        """
        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)
        return [
            self.ve_pho_bien_theo_the_loai(thu_muc),
            self.ve_thoi_luong_hai_giai_doan(thu_muc),
            self.ve_phan_phoi_hai_moc(thu_muc),
        ]


    def ve_tat_ca(self, thu_muc_ra: str | Path) -> list[Path]:
        """Ten goi tuong thich voi chay.py de ve va luu tat ca bieu do.

        Tham so:
            thu_muc_ra: duong dan thu muc luu cac tep hinh anh.

        Tra ve:
            Danh sach duong dan cac tep PNG da tao.
        """
        return self.xuat_tat_ca(thu_muc_ra)


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve cac bieu do ket qua tu du lieu sach va luu vao thu_muc_ra.

    Tham so:
        df: bang du lieu da lam sach.
        thu_muc_ra: duong dan thu muc luu bieu do PNG.

    Tra ve:
        Danh sach duong dan cac tep PNG da duoc tao.

    Ngoai le:
        LoiDuLieuSpotify: khi bang du lieu rong hoac khong hop le.
        ThieuCotError: khi thieu cot bat buoc.
    """
    bo_ve = BoVeBieuDoSpotify(df)
    return bo_ve.xuat_tat_ca(thu_muc_ra)
