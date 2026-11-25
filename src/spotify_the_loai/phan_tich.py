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