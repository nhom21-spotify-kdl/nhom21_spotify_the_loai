from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd


class LoiPhanTichDuLieu(Exception):
    """Ngoai le khi du lieu hoac cau hinh phan tich khong hop le."""


class ThieuCotPhanTichError(LoiPhanTichDuLieu):
    """Ngoai le khi bang du lieu thieu cot bat buoc cho phan tich."""


class BoPhanTichTheLoai:
    """Phan tich do pho bien trung vi va bien dong thoi luong theo nhom the loai."""

    def __init__(self, df_sach: pd.DataFrame, cau_hinh: dict[str, Any]) -> None:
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

    def _loc_va_quy_goi_thoi_luong(self) -> pd.DataFrame:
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
