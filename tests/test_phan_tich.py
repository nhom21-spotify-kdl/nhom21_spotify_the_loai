import numpy as np
import pandas as pd
import pytest

from spotify_the_loai.phan_tich import (
    BoPhanTichTheLoai,
    LoiPhanTichDuLieu,
    ThieuCotPhanTichError,
)


def _cau_hinh_mau():
    return {
        "loc_thoi_gian": {
            "nam_bat_dau": 1970,
            "nam_ket_thuc": 2020,
        },
        "quy_tac_hop_nhat": {
            "loai_tru_khi_xep_hang": ["other"],
        },
    }


def _du_lieu_mau():
    return pd.DataFrame(
        {
            "nam_phat_hanh": [1970, 1970, 2020, 2020, 1970, 2020, 2020],
            "the_loai_chinh": ["pop", "rock", "pop", "rock", "pop", "rock", "other"],
            "popularity": [50, 60, 82, 74, 54, 70, 95],
            "duration_ms": [240000, 270000, 180000, 210000, 220000, 195000, 120000],
        }
    )


def test_tinh_thong_ke_the_loai_va_loai_tru():
    bo_phan_tich = BoPhanTichTheLoai(_du_lieu_mau(), _cau_hinh_mau())
    bang = bo_phan_tich.tinh_thong_ke_the_loai()

    assert list(bang["the_loai_chinh"]) == ["rock", "pop"]
    assert bang.loc[0, "so_bai_hat"] == 3
    assert bang.loc[0, "trung_vi_do_pho_bien"] == 70.0
    assert np.isclose(bang.loc[0, "trung_vi_thoi_luong_phut"], 3.5)


def test_tinh_bien_dong_hai_moc():
    bo_phan_tich = BoPhanTichTheLoai(_du_lieu_mau(), _cau_hinh_mau())
    bang_bien_dong = bo_phan_tich.tinh_bien_dong_hai_moc()

    assert "phan_tram_thay_doi" in bang_bien_dong.columns
    assert set(bang_bien_dong["the_loai_chinh"]) == {"pop", "rock"}


def test_ket_qua_tom_tat_va_ngoai_le():
    bo_phan_tich = BoPhanTichTheLoai(_du_lieu_mau(), _cau_hinh_mau())
    tom_tat = bo_phan_tich.ket_qua_tom_tat

    assert tom_tat["nhom_pho_bien_nhat"] == "rock"
    assert tom_tat["nhom_it_pho_bien_nhat"] == "pop"
    assert np.isclose(tom_tat["chenh_lech_do_pho_bien"], 16.0)

    df_thieu_cot = _du_lieu_mau().drop(columns=["popularity"])
    with pytest.raises(ThieuCotPhanTichError):
        BoPhanTichTheLoai(df_thieu_cot, _cau_hinh_mau())

    df_rong = pd.DataFrame(columns=["nam_phat_hanh", "the_loai_chinh", "popularity", "duration_ms"])
    with pytest.raises(LoiPhanTichDuLieu):
        BoPhanTichTheLoai(df_rong, _cau_hinh_mau())