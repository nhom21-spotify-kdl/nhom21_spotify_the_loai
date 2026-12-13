"""Mo-dun ve va xuat cac bieu do phan tich the loai am nhac Spotify."""

from pathlib import Path

import pandas as pd
from matplotlib.figure import Figure
from matplotlib.patches import Patch

from .cau_hinh import doc_cau_hinh
from .lop_co_so import LoiCauHinhError, LoiDuLieuSpotify
from .phan_tich import BoPhanTichTheLoai


class BoVeBieuDoSpotify:
    """Tao va luu cac bieu do truc quan hoa ket qua phan tich Spotify."""

    def __init__(
        self, bo_phan_tich: BoPhanTichTheLoai, dpi: int = 150
    ) -> None:
        """Khoi tao bo ve bieu do tu doi tuong phan tich da kiem tra du lieu.

        Tham so:
            bo_phan_tich: doi tuong BoPhanTichTheLoai da loc va tong hop du lieu.
            dpi: do phan giai anh PNG xuat ra (mac dinh 150).

        Ngoai le:
            LoiCauHinhError: khi dpi <= 0.
        """
        if int(dpi) <= 0:
            raise LoiCauHinhError(f"Gia tri dpi phai lon hon 0 (nhan {dpi}).")
        self._bo = bo_phan_tich
        self._dpi = int(dpi)

    def _nhom_cao_thap(self) -> list[str]:
        """Lay ten cac nhom pho bien nhat va it pho bien nhat (gom ca nhom dong hang).

        Tra ve:
            Danh sach ten nhom khong trung lap, nhom pho bien nhat dung truoc.
        """
        bang = self._bo.bang_the_loai
        diem = bang["trung_vi_do_pho_bien"]
        cao = list(bang.loc[diem == diem.max(), "the_loai_chinh"])
        thap = list(bang.loc[diem == diem.min(), "the_loai_chinh"])
        return list(dict.fromkeys([*cao, *thap]))

    @staticmethod
    def _nhan_moc(moc: list[int]) -> str:
        """Tao nhan 'nam' hoac 'nam_dau-nam_cuoi' cho mot moc thoi gian.

        Tham so:
            moc: danh sach [nam_dau, nam_cuoi].

        Tra ve:
            Chuoi nhan cua moc.
        """
        return str(moc[0]) if moc[0] == moc[1] else f"{moc[0]}-{moc[1]}"

    def ve_pho_bien_theo_the_loai(self, thu_muc_ra: Path) -> Path:
        """Ve bieu do cot ngang so sanh diem pho bien trung vi giua cac nhom the loai.

        Tham so:
            thu_muc_ra: thu muc dich de luu tep PNG.

        Tra ve:
            Duong dan tep PNG da luu.

        Ngoai le:
            LoiDuLieuSpotify: khi du lieu dau vao rong hoac khong hop le.
            ThieuCotError: khi thieu cot bat buoc.
        """
        tong_hop = self._bo.bang_the_loai.sort_values(
            by=["trung_vi_do_pho_bien", "the_loai_chinh"],
            ascending=[True, False],
        ).reset_index(drop=True)

        diem_cao = float(tong_hop["trung_vi_do_pho_bien"].max())
        diem_thap = float(tong_hop["trung_vi_do_pho_bien"].min())

        mau_sac = []
        for diem in tong_hop["trung_vi_do_pho_bien"]:
            if diem == diem_cao:
                mau_sac.append("#C84B72")
            elif diem == diem_thap:
                mau_sac.append("#FCE1E8")
            else:
                mau_sac.append("#F29BB2")

        fig = Figure(figsize=(9.4, 5))
        ax = fig.subplots()
        bars = ax.barh(
            tong_hop["the_loai_chinh"],
            tong_hop["trung_vi_do_pho_bien"],
            color=mau_sac,
        )
        nam_bd, nam_kt = self._bo._bo_loc.khoang_nam
        ax.set_xlim(
            left=0,
            right=max(100.0, diem_cao * 1.25),
        )
        ax.set_xlabel("Điểm phổ biến trung vị (thang điểm 0–100)")
        ax.set_ylabel("Nhóm thể loại âm nhạc")
        ax.set_title(
            f"Độ phổ biến trung vị theo nhóm thể loại ({nam_bd}–{nam_kt})",
            fontweight="bold",
        )
        ax.legend(
            handles=[
                Patch(color="#C84B72", label="Cao nhất"),
                Patch(color="#F29BB2", label="Các nhóm còn lại"),
                Patch(
                    color="#FCE1E8",
                    label="Thấp nhất (đồng hạng nếu bằng điểm)",
                ),
            ],
            loc="lower right",
        )
        ax.grid(axis="x", linestyle="--", alpha=0.4)

        for idx, bar in enumerate(bars):
            gia_tri = bar.get_width()
            so_bai = int(tong_hop.loc[idx, "so_bai_hat"])
            ax.text(
                gia_tri + 1.0,
                bar.get_y() + bar.get_height() / 2,
                f"{gia_tri:.1f} (n={so_bai:,})",
                va="center",
                fontsize=8.5,
            )

        tep_ra = thu_muc_ra / "h1_pho_bien_theo_the_loai.png"
        fig.tight_layout()
        fig.savefig(tep_ra, dpi=self._dpi)
        return tep_ra

    def ve_thoi_luong_hai_giai_doan(self, thu_muc_ra: Path) -> Path:
        """Ve bieu do so sanh thoi luong trung vi giua hai giai doan cua nhom cao/thap nhat.

        Tham so:
            thu_muc_ra: thu muc dich de luu tep PNG.

        Tra ve:
            Duong dan tep PNG da luu.

        Ngoai le:
            LoiDuLieuSpotify: khi khong nhom nao co du lieu o ca hai moc.
            ThieuCotError: khi thieu cot bat buoc.
        """
        nhom_chon = self._nhom_cao_thap()
        bien_dong = self._bo.bang_bien_dong.set_index("the_loai_chinh")
        nhom_chon = [n for n in nhom_chon if n in bien_dong.index]
        if not nhom_chon:
            raise LoiDuLieuSpotify("Khong nhom nao co du lieu o ca hai moc de ve.")
        gia_tri_cu = [float(bien_dong.loc[n, "trung_vi_moc_dau"]) for n in nhom_chon]
        gia_tri_moi = [float(bien_dong.loc[n, "trung_vi_moc_cuoi"]) for n in nhom_chon]

        loc_tg = self._bo._cau_hinh["loc_thoi_gian"]
        moc_cu, moc_moi = loc_tg["moc_qua_khu"], loc_tg["moc_hien_tai"]
        nhan_cu = self._nhan_moc(moc_cu)
        nhan_moi = self._nhan_moc(moc_moi)

        vi_tri = list(range(len(nhom_chon)))
        do_rong = 0.35

        fig = Figure(figsize=(8.5, 5.2))
        ax = fig.subplots()
        bars_cu = ax.bar(
            [x - do_rong / 2 for x in vi_tri],
            gia_tri_cu,
            width=do_rong,
            color="#A6CEE3",
            label=f"Giai đoạn {nhan_cu} (phút)",
        )
        bars_moi = ax.bar(
            [x + do_rong / 2 for x in vi_tri],
            gia_tri_moi,
            width=do_rong,
            color="#4E84B4",
            label=f"Giai đoạn {nhan_moi} (phút)",
        )

        gia_tri_max = max([*gia_tri_cu, *gia_tri_moi, 1.0])
        ax.set_ylim(bottom=0, top=gia_tri_max * 1.25)
        ax.set_xticks(vi_tri)
        ax.set_xticklabels(
            [
                f"{n}\n({bien_dong.loc[n, 'phan_tram_thay_doi']:+.2f}%)"
                for n in nhom_chon
            ]
        )
        ax.set_xlabel("Nhóm thể loại (phổ biến nhất và ít phổ biến nhất)")
        ax.set_ylabel("Thời lượng trung vị (phút)")
        ax.set_title(
            "Thay đổi thời lượng trung vị giữa hai giai đoạn",
            fontweight="bold",
        )
        ax.legend(loc="upper right")
        ax.grid(axis="y", linestyle="--", alpha=0.4)

        for bars in (bars_cu, bars_moi):
            for bar in bars:
                cao_cot = bar.get_height()
                ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    cao_cot + gia_tri_max * 0.02,
                    f"{cao_cot:.2f}",
                    ha="center",
                    va="bottom",
                    fontsize=8.5,
                )

        tep_ra = thu_muc_ra / "h2_thoi_luong_hai_giai_doan.png"
        fig.tight_layout()
        fig.savefig(tep_ra, dpi=self._dpi)
        return tep_ra

    def ve_phan_phoi_hai_moc(self, thu_muc_ra: Path) -> Path:
        """Ve bieu do hop phan phoi thoi luong (phut) theo tung nhom cao/thap nhat.

        Tham so:
            thu_muc_ra: thu muc dich de luu tep PNG.

        Tra ve:
            Duong dan tep PNG da luu.

        Ngoai le:
            LoiDuLieuSpotify: khi khong nhom nao co du lieu o ca hai moc.
            ThieuCotError: khi thieu cot bat buoc.
        """
        df_hai_moc = self._bo.phan_phoi_hai_moc
        loc_tg = self._bo._cau_hinh["loc_thoi_gian"]
        moc_cu, moc_moi = loc_tg["moc_qua_khu"], loc_tg["moc_hien_tai"]
        cac_moc = [
            (self._nhan_moc(moc_cu), "#B7E4C7", moc_cu),
            (self._nhan_moc(moc_moi), "#529E73", moc_moi),
        ]

        nhom_hop_le = []
        df_loc = getattr(self._bo, "_df_loc", None)
        for nhom in self._nhom_cao_thap():
            if "the_loai_chinh" in df_hai_moc.columns:
                df_nhom = df_hai_moc[df_hai_moc["the_loai_chinh"] == nhom]
                theo_moc = [
                    df_nhom.loc[df_nhom["moc"] == nhan, "thoi_luong_phut"].tolist()
                    for nhan, _, _ in cac_moc
                ]
            elif df_loc is not None:
                df_nhom = df_loc[df_loc["the_loai_chinh"] == nhom]
                theo_moc = [
                    df_nhom.loc[
                        df_nhom["nam_phat_hanh"].between(m[0], m[1]),
                        "thoi_luong_phut",
                    ].tolist()
                    for _, _, m in cac_moc
                ]
            else:
                theo_moc = []
            if theo_moc and all(theo_moc):
                nhom_hop_le.append((nhom, theo_moc))
        if not nhom_hop_le:
            raise LoiDuLieuSpotify("Khong nhom nao co du lieu o ca hai moc de ve.")

        du_lieu, vi_tri, mau, vi_tri_nhom, nhan_nhom = [], [], [], [], []
        for i, (nhom, theo_moc) in enumerate(nhom_hop_le):
            co_so = 3 * i + 1
            for j, ds in enumerate(theo_moc):
                du_lieu.append(ds)
                vi_tri.append(co_so + j)
                mau.append(cac_moc[j][1])
            vi_tri_nhom.append(co_so + 0.5)
            nhan_nhom.append(
                f"{nhom}\n(n={len(theo_moc[0]):,} | {len(theo_moc[1]):,})"
            )

        fig = Figure(figsize=(9, 5.2))
        ax = fig.subplots()
        hop = ax.boxplot(
            du_lieu, positions=vi_tri, widths=0.8, patch_artist=True, showfliers=False
        )
        for patch, mau_hop in zip(hop["boxes"], mau):
            patch.set_facecolor(mau_hop)
        for duong_tv in hop["medians"]:
            gia_tri = float(duong_tv.get_ydata()[0])
            ax.text(
                float(duong_tv.get_xdata().mean()),
                gia_tri,
                f"{gia_tri:.2f}",
                ha="center",
                va="bottom",
                fontsize=8.5,
            )
        ax.set_xticks(vi_tri_nhom)
        ax.set_xticklabels(nhan_nhom)
        _, y_top = ax.get_ylim()
        ax.set_ylim(bottom=0, top=y_top * 1.15)
        ax.set_xlabel(
            "Nhóm thể loại (n = số bài ở mốc đầu | mốc cuối; không vẽ giá trị ngoại lệ)"
        )
        ax.set_ylabel("Thời lượng bài hát (phút)")
        ax.set_title(
            "Phân phối thời lượng của nhóm cao nhất và thấp nhất giữa hai mốc",
            fontweight="bold",
        )
        ax.legend(
            handles=[Patch(color=m, label=f"Giai đoạn {nhan}") for nhan, m, _ in cac_moc],
            loc="upper right",
        )
        ax.grid(axis="y", linestyle="--", alpha=0.4)

        tep_ra = thu_muc_ra / "h3_phan_phoi_hai_moc.png"
        fig.tight_layout()
        fig.savefig(tep_ra, dpi=self._dpi)
        return tep_ra

    def ve_tat_ca(self, thu_muc_ra: str | Path) -> list[Path]:
        """Ve va luu tat ca bieu do vao thu muc dich.

        Tham so:
            thu_muc_ra: duong dan thu muc luu cac tep hinh anh.

        Tra ve:
            Danh sach duong dan cac tep PNG da tao.

        Ngoai le:
            LoiDuLieuSpotify: khi du lieu dau vao rong hoac thieu moc so sanh.
            ThieuCotError: khi thieu cot bat buoc.
        """
        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)
        return [
            self.ve_pho_bien_theo_the_loai(thu_muc),
            self.ve_thoi_luong_hai_giai_doan(thu_muc),
            self.ve_phan_phoi_hai_moc(thu_muc),
        ]


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve cac bieu do ket qua tu du lieu sach va luu vao thu_muc_ra.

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
    bo_phan_tich = BoPhanTichTheLoai(df, cau_hinh)
    dpi = int(cau_hinh["bieu_do"]["dpi"])
    bo_ve = BoVeBieuDoSpotify(bo_phan_tich, dpi=dpi)
    return bo_ve.ve_tat_ca(thu_muc_ra)