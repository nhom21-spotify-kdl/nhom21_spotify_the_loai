"""Kiem thu don vi cho mo-dun bieu_do (BoVeBieuDoSpotify va ve_bieu_do)."""

import sys
from pathlib import Path

import pandas as pd
import pytest

GOC_DU_AN = Path(__file__).resolve().parent.parent
SRC_DIR = GOC_DU_AN / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from spotify_the_loai.bieu_do import BoVeBieuDoSpotify, ve_bieu_do  # noqa: E402
from spotify_the_loai.lop_co_so import LoiDuLieuSpotify, ThieuCotError  # noqa: E402


def _du_lieu_sach_mau() -> pd.DataFrame:
    """Tao bang du lieu sach gia lap nho cho kiem thu ve bieu do."""
    return pd.DataFrame(
        {
            "nam_phat_hanh": [1972, 1975, 2015, 2018, 1974, 2016],
            "the_loai_chinh": ["Pop", "Pop", "Pop", "Pop", "Rock", "Rock"],
            "popularity": [60, 65, 80, 85, 45, 50],
            "duration_ms": [240000, 230000, 190000, 180000, 300000, 260000],
        }
    )


def test_ve_bieu_do_tao_tep_png(tmp_path: Path) -> None:
    """Truong hop thuong: ve_bieu_do tao du cac tep PNG trong thu_muc_ra."""
    df_mau = _du_lieu_sach_mau()
    ket_qua = ve_bieu_do(df_mau, tmp_path)

    assert len(ket_qua) == 3
    for tep in ket_qua:
        assert tep.exists()
        assert tep.suffix == ".png"
        assert tep.stat().st_size > 0


def test_ve_bieu_do_bang_rong(tmp_path: Path) -> None:
    """Ca bien: bang du lieu rong phai phat LoiDuLieuSpotify."""
    df_rong = _du_lieu_sach_mau().iloc[0:0]
    with pytest.raises(LoiDuLieuSpotify):
        ve_bieu_do(df_rong, tmp_path)


def test_ve_bieu_do_thieu_cot_bat_buoc(tmp_path: Path) -> None:
    """Ca bien: thieu cot bat buoc phai phat ThieuCotError."""
    df_thieu = _du_lieu_sach_mau().drop(columns=["popularity"])
    with pytest.raises(ThieuCotError):
        ve_bieu_do(df_thieu, tmp_path)


def test_ve_bieu_do_cot_toan_gia_tri_thieu(tmp_path: Path) -> None:
    """Ca bien: cot popularity toan NaN phai phat LoiDuLieuSpotify."""
    df_nan = _du_lieu_sach_mau()
    df_nan["popularity"] = None
    with pytest.raises(LoiDuLieuSpotify):
        ve_bieu_do(df_nan, tmp_path)


def test_ve_bieu_do_khong_sua_dau_vao(tmp_path: Path) -> None:
    """Dam bao ve_bieu_do khong lam thay doi DataFrame truyen vao."""
    df_mau = _du_lieu_sach_mau()
    df_ban_dau = df_mau.copy()

    _ = BoVeBieuDoSpotify(df_mau).xuat_tat_ca(tmp_path)
    pd.testing.assert_frame_equal(df_mau, df_ban_dau)


def test_ve_bieu_do_tu_bo_phan_tich(tmp_path: Path) -> None:
    """Tuong thich voi chay.py khi truyen doi tuong BoPhanTichTheLoai va dpi."""

    class _GiaLapPhanTich:
        def __init__(self, df: pd.DataFrame) -> None:
            self._df_loc = df
            self._cau_hinh = {
                "loc_thoi_gian": {
                    "nam_bat_dau": 1970,
                    "nam_ket_thuc": 2020,
                    "moc_qua_khu": [1970, 1979],
                    "moc_hien_tai": [2010, 2020],
                }
            }

    ket_qua = BoVeBieuDoSpotify(_GiaLapPhanTich(_du_lieu_sach_mau()), 150).ve_tat_ca(
        tmp_path
    )
    assert len(ket_qua) == 3
    assert all(tep.exists() for tep in ket_qua)
