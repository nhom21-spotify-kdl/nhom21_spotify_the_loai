import numpy as np
import pandas as pd


class LoiPhanTichDuLieu(Exception):
    """Ngoai le khi du lieu hoac cau hinh phan tich khong hop le."""


class ThieuCotPhanTichError(LoiPhanTichDuLieu):
    """Ngoai le khi bang du lieu thieu cot bat buoc cho phan tich."""


class BoPhanTichTheLoai:
    """Phan tich do pho bien trung vi va bien dong thoi luong theo nhom the loai."""

    def __init__(self, df_sach, cau_hinh) -> None:
        """Khoi tao bo phan tich voi ban sao du lieu sach va tu dien cau hinh.
        Tham so:
            df_sach: bang du lieu da lam sach.
            cau_hinh: tu dien tham so doc tu cau_hinh.yaml.
        Ngoai le:
            LoiPhanTichDuLieu: khi df_sach rong hoac cau hinh thieu muc can thiet.
            ThieuCotPhanTichError: khi df_sach thieu cot bat buoc.
        """
        if df_sach is None or df_sach.empty:
            raise LoiPhanTichDuLieu("Bang du lieu df_sach dang rong, khong the phan tich.")

        cot_bat_buoc = ["nam_phat_hanh", "the_loai_chinh", "popularity", "duration_ms"]
        cot_thieu = [c for c in cot_bat_buoc if c not in df_sach.columns]
        if cot_thieu:
            raise ThieuCotPhanTichError(
                f"Bang df_sach thieu cot bat buoc: {', '.join(cot_thieu)}."
            )

        if "loc_thoi_gian" not in cau_hinh or "quy_tac_hop_nhat" not in cau_hinh:
            raise LoiPhanTichDuLieu(
                "Cau hinh thieu 'loc_thoi_gian' hoac 'quy_tac_hop_nhat'."
            )

        self.df = df_sach.copy()
        self.cau_hinh = cau_hinh
        self._ket_qua: dict[str, object] | None = None

    def _loc_va_quy_doi_thoi_luong(self) -> pd.DataFrame:
        """Quy doi duration_ms sang phut bang Numpy va loc theo cau hinh.
        Tra ve:
            Bang du lieu da quy foi thoi luong phut va loc theo nam/nhom.
        Ngoai le:
            LoiPhanTichDuLieu: khi khogn con ban ghihop le sau khi loc.
        """
        df_ket_qua = self.df.copy()
        ms_arr = df_ket_qua["duration_ms"].to_numpy(dtype=np.float64)
        df_ket_qua["thoi_luong_phut"] = ms_arr / 60000

        loc_tg = self.cau_hinh["loc_thoi_gian"]
        nam_bd = int(loc_tg["nam_bat_dau"])
        nam_kt = int(loc_tg["nam_ket_thuc"])
        loai_tru = set(
            self.cau_hinh["quy_tac_hop_nhat"].get("loai_tru_khi_xep_hang", [])
        )

        df_ket_qua = df_ket_qua[
            (df_ket_qua["nam_phat_hanh"] >= nam_bd)
            & (df_ket_qua["nam_phat_hanh"] <= nam_kt)
            & (df_ket_qua["the_loai_chinh"].isin(loai_tru) == False)
        ]
        if df_ket_qua.empty:
            raise LoiPhanTichDuLieu(
                "Khong con ban ghi hop le sau khi loc giai doan va nhom the loai"
            )
        return df_ket_qua

    def tinh_thong_ke_the_loai(self) -> pd.DataFrame:
        """Tinh trung vi do pho bien va thoi luong phut theo tung nhom the loai.
        Tra ve:
            Bang tong hop gom ten the loai, so bai hat, trung vi do pho bien va thoi luong.
        """
        df_hop_le = self._loc_va_quy_doi_thoi_luong()
        bang_tong_hop = (
            df_hop_le.groupby("the_loai_chinh", as_index=False)
            .agg(
                so_bai_hat=("popularity", "count"),
                trung_vi_do_pho_bien=("popularity", "median"),
                trung_vi_thoi_luong_phut=("thoi_luong_phut", "median"),
            )
            .sort_values(by="trung_vi_do_pho_bien", ascending=False)
            .reset_index(drop=True)
        )
        return bang_tong_hop

    def tinh_bien_dong_hai_moc(self) -> pd.DataFrame:
        """Tinh ty le phan tram thay doi thoi luong trung vi giua hai moc thoi gian cau hinh.

        Tra ve:
            Bang so sanh thoi luong trung vi tai moc dau, moc cuoi va phan tram thay doi.

        Ngoai le:
            LoiPhanTichDuLieu: khi cau hinh thieu moc nam hoac khong co du lieu o hai moc.
        """
        loc_tg = self.cau_hinh["loc_thoi_gian"]
        moc_dau = loc_tg.get(
            "moc_qua_khu", [loc_tg["nam_bat_dau"], loc_tg["nam_bat_dau"]]
        )
        moc_cuoi = loc_tg.get(
            "moc_hien_tai", [loc_tg["nam_ket_thuc"], loc_tg["nam_ket_thuc"]]
        )

        nam_dau_bd, nam_dau_kt = int(moc_dau[0]), int(moc_dau[1])
        nam_cuoi_bd, nam_cuoi_kt = int(moc_cuoi[0]), int(moc_cuoi[1])

        cot_dau = (
            f"thoi_luong_{nam_dau_bd}"
            if nam_dau_bd == nam_dau_kt
            else f"thoi_luong_{nam_dau_bd}_{nam_dau_kt}"
        )
        cot_cuoi = (
            f"thoi_luong_{nam_cuoi_bd}"
            if nam_cuoi_bd == nam_cuoi_kt
            else f"thoi_luong_{nam_cuoi_bd}_{nam_cuoi_kt}"
        )

        df_hop_le = self._loc_va_quy_doi_thoi_luong()
        df_dau = df_hop_le[
            (df_hop_le["nam_phat_hanh"] >= nam_dau_bd)
            & (df_hop_le["nam_phat_hanh"] <= nam_dau_kt)
        ]
        df_cuoi = df_hop_le[
            (df_hop_le["nam_phat_hanh"] >= nam_cuoi_bd)
            & (df_hop_le["nam_phat_hanh"] <= nam_cuoi_kt)
        ]

        if df_dau.empty or df_cuoi.empty:
            raise LoiPhanTichDuLieu(
                f"Khong du du lieu tai hai moc thoi gian {moc_dau} va {moc_cuoi}."
            )

        tv_dau = df_dau.groupby("the_loai_chinh")["thoi_luong_phut"].median()
        tv_cuoi = df_cuoi.groupby("the_loai_chinh")["thoi_luong_phut"].median()

        bang_so_sanh = pd.DataFrame(
            {
                cot_dau: tv_dau,
                cot_cuoi: tv_cuoi,
            }
        ).dropna()

        if bang_so_sanh.empty:
            raise LoiPhanTichDuLieu(
                "Khong co nhom the loai nao xuat hien o ca hai moc thoi gian de so sanh."
            )

        gia_tri_dau = bang_so_sanh[cot_dau].to_numpy(dtype=np.float64)
        gia_tri_cuoi = bang_so_sanh[cot_cuoi].to_numpy(dtype=np.float64)
        bang_so_sanh["phan_tram_thay_doi"] = np.where(
            gia_tri_dau != 0,
            ((gia_tri_cuoi - gia_tri_dau) / gia_tri_dau) * 100.0,
            np.nan,
        )

        return bang_so_sanh.reset_index()

    def phan_tich_tong_hop(self) -> dict[str, object]:
        """Chay toan bo phan tich va luu ket qua tom tat vao bo nho dem.
        Tra ve:
            Tu dien chua bang tong hop, chenh lech pho bien va bang bien dong thoi luong.
        """
        bang_the_loai = self.tinh_thong_ke_the_loai()
        bang_bien_dong = self.tinh_bien_dong_hai_moc()

        nhom_cao_nhat = str(bang_the_loai.loc[0, "the_loai_chinh"])
        diem_cao_nhat = float(bang_the_loai.loc[0, "trung_vi_do_pho_bien"])

        vi_tri_cuoi = len(bang_the_loai) - 1
        nhom_thap_nhat = str(bang_the_loai.loc[vi_tri_cuoi, "the_loai_chinh"])
        diem_thap_nhat = float(bang_the_loai.loc[vi_tri_cuoi, "trung_vi_do_pho_bien"])

        chenh_lech = diem_cao_nhat - diem_thap_nhat

        self._ket_qua = {
            "bang_the_loai": bang_the_loai,
            "bang_bien_dong": bang_bien_dong,
            "nhom_pho_bien_nhat": nhom_cao_nhat,
            "diem_trung_vi_cao_nhat": diem_cao_nhat,
            "nhom_it_pho_bien_nhat": nhom_thap_nhat,
            "diem_trung_vi_thap_nhat": diem_thap_nhat,
            "chenh_lech_do_pho_bien": chenh_lech,
        }
        return self._ket_qua

    @property
    def ket_qua_tom_tat(self) -> dict[str, object]:
        """Tra ve ket qua phan tich tom tat (tu dong tinh neu chua chay)."""
        if self._ket_qua is None:
            return self.phan_tich_tong_hop()
        return self._ket_qua

