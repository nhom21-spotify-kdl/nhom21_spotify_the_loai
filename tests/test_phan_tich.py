"""Kiem thu don vi cho mo-dun phan_tich.py theo chuan muc 5.5."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from spotify_the_loai.lop_co_so import (
    LoiCauHinhError,
    LoiDuLieuSpotify,
    ThieuCotError,
)
from spotify_the_loai.phan_tich import (
    BoLocDuLieu,
    BoPhanTichTheLoai,
    tong_hop,
    tra_loi_cau_hoi,
)


def _cau_hinh_mau() -> dict:
    """Tao tu dien cau hinh hop le dung cho kiem thu don vi."""
    return {
        "du_an": {"seed": 2026},
        "duong_dan": {
            "tracks_tho": "data/raw/tracks.csv",
            "artists_tho": "data/raw/artists.csv",
            "thu_muc_hinh": "ket_qua/hinh",
            "thu_muc_bang": "ket_qua/bang",
            "tom_tat_json": "ket_qua/tom_tat.json",
            "nhat_ky_log": "ket_qua/nhat_ky.log",
        },
        "loc_thoi_gian": {
            "nam_bat_dau": 1970,
            "nam_ket_thuc": 2020,
            "moc_qua_khu": [1970, 1979],
            "moc_hien_tai": [2010, 2020],
        },
        "cot_bat_buoc": {"tracks": ["id"], "artists": ["id"]},
        "quy_tac_hop_nhat": {
            "cach_lay_nghe_si": "nghe_si_dau_tien",
            "loai_tru_khi_xep_hang": ["other"],
        },
    }


def _ghi_cau_hinh_tam(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Ghi cau_hinh.yaml vao thu muc tam va chuyen thu muc lam viec sang do."""
    tep = tmp_path / "cau_hinh.yaml"
    with open(tep, "w", encoding="utf-8") as f:
        yaml.safe_dump(_cau_hinh_mau(), f, allow_unicode=True)
    monkeypatch.chdir(tmp_path)


def _du_lieu_mau() -> pd.DataFrame:
    """Tao bang du lieu mau nho da biet truoc dap so tinh tay."""
    return pd.DataFrame(
        {
            "nam_phat_hanh": [1970, 1970, 2020, 2020, 1970, 2020, 2020],
            "the_loai_chinh": ["pop", "rock", "pop", "rock", "pop", "rock", "other"],
            "popularity": [50, 60, 82, 74, 54, 70, 95],
            "duration_ms": [240000, 270000, 180000, 210000, 220000, 195000, 120000],
        }
    )


def test_tong_hop_truong_hop_thuong(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Kiem tra ham cong khai tong_hop nhom dung va loai tru nhom ngoai le."""
    _ghi_cau_hinh_tam(tmp_path, monkeypatch)
    bang = tong_hop(_du_lieu_mau(), ["the_loai_chinh"])

    assert list(bang["the_loai_chinh"]) == ["rock", "pop"]
    assert bang.loc[0, "so_bai_hat"] == 3
    assert bang.loc[0, "trung_vi_do_pho_bien"] == 70.0
    assert np.isclose(bang.loc[0, "trung_vi_thoi_luong_phut"], 3.5)


def test_tong_hop_bang_rong(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ca bien 1: bang rong phai nem LoiDuLieuSpotify."""
    _ghi_cau_hinh_tam(tmp_path, monkeypatch)
    df_rong = pd.DataFrame(
        columns=["nam_phat_hanh", "the_loai_chinh", "popularity", "duration_ms"]
    )
    with pytest.raises(LoiDuLieuSpotify):
        tong_hop(df_rong, ["the_loai_chinh"])


def test_tong_hop_thieu_cot_bat_buoc(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ca bien 2: thieu cot bat buoc phai nem ThieuCotError."""
    _ghi_cau_hinh_tam(tmp_path, monkeypatch)
    df_thieu_cot = _du_lieu_mau().drop(columns=["popularity"])
    with pytest.raises(ThieuCotError):
        tong_hop(df_thieu_cot, ["the_loai_chinh"])


def test_tong_hop_cot_toan_gia_tri_thieu(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ca bien 3: cot bat buoc toan NaN phai nem LoiDuLieuSpotify."""
    _ghi_cau_hinh_tam(tmp_path, monkeypatch)
    df_nan = _du_lieu_mau()
    df_nan["duration_ms"] = np.nan
    with pytest.raises(LoiDuLieuSpotify):
        tong_hop(df_nan, ["the_loai_chinh"])


def test_tra_loi_cau_hoi_bat_bien(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Kiem thu bat bien: doi chieu ket qua ham tra_loi_cau_hoi voi so tinh tay."""
    _ghi_cau_hinh_tam(tmp_path, monkeypatch)
    tom_tat = tra_loi_cau_hoi(_du_lieu_mau())

    assert tom_tat["nhom_pho_bien_nhat"] == "rock"
    assert tom_tat["nhom_it_pho_bien_nhat"] == "pop"
    assert np.isclose(tom_tat["chenh_lech_do_pho_bien"], 16.0)


def test_tra_loi_cau_hoi_khong_sua_df_goc(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Kiem tra goi tra_loi_cau_hoi khong lam thay doi DataFrame dau vao."""
    _ghi_cau_hinh_tam(tmp_path, monkeypatch)
    df_goc = _du_lieu_mau()
    ban_sao = df_goc.copy()
    _ = tra_loi_cau_hoi(df_goc)
    pd.testing.assert_frame_equal(df_goc, ban_sao)


def test_tinh_bien_dong_hai_moc() -> None:
    """Kiem tra bang bien dong thoi luong giua hai moc thoi gian."""
    bo_phan_tich = BoPhanTichTheLoai(_du_lieu_mau(), _cau_hinh_mau())
    bang_bien_dong = bo_phan_tich.tinh_bien_dong_hai_moc()

    assert "phan_tram_thay_doi" in bang_bien_dong.columns
    assert set(bang_bien_dong["the_loai_chinh"]) == {"pop", "rock"}


def test_bo_loc_du_lieu_khoang_nam_sai() -> None:
    """Kiem tra nem LoiCauHinhError khi nam_bat_dau > nam_ket_thuc."""
    with pytest.raises(LoiCauHinhError):
        BoLocDuLieu(nam_bat_dau=2020, nam_ket_thuc=1970, loai_tru=[])