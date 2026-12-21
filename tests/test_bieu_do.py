"""Kiem thu don vi cho mo-dun bieu_do (BoVeBieuDoSpotify va ve_bieu_do)."""

import sys
from pathlib import Path

import pandas as pd
import pytest
import yaml

GOC_DU_AN = Path(__file__).resolve().parent.parent
SRC_DIR = GOC_DU_AN / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from spotify_the_loai.bieu_do import BoVeBieuDoSpotify, ve_bieu_do  # noqa: E402
from spotify_the_loai.lop_co_so import LoiDuLieuSpotify, ThieuCotError  # noqa: E402
from spotify_the_loai.phan_tich import BoPhanTichTheLoai  # noqa: E402


def _cau_hinh_mau() -> dict:
    """Tao tu dien cau hinh day du cac khoa bat buoc cho kiem thu ve bieu do."""
    return {
        "du_an": {"seed": 2026},
        "duong_dan": {
            "tracks_tho": "data/raw/tracks.csv",
            "artists_tho": "data/raw/artists.csv",
            "du_lieu_trung_gian": "data/interim/hop_nhat.csv",
            "du_lieu_sach": "data/processed/sach.csv",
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
            "loai_tru_khi_xep_hang": ["Khac"],
        },
        "nhom_the_loai": {"Pop": ["pop"], "Rock": ["rock"]},
        "phan_tich": {"so_bai_toi_thieu": 1},
        "bieu_do": {"dpi": 150},
    }


def _ghi_cau_hinh_tam(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Ghi cau_hinh.yaml vao thu muc tam va chuyen thu muc lam viec sang do."""
    tep = tmp_path / "cau_hinh.yaml"
    with open(tep, "w", encoding="utf-8") as f:
        yaml.safe_dump(_cau_hinh_mau(), f, allow_unicode=True)
    monkeypatch.chdir(tmp_path)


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


def test_ve_bieu_do_tao_tep_png(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Truong hop thuong: ve_bieu_do tao du cac tep PNG trong thu_muc_ra."""
    _ghi_cau_hinh_tam(tmp_path, monkeypatch)
    df_mau = _du_lieu_sach_mau()
    ket_qua = ve_bieu_do(df_mau, tmp_path / "hinh")

    assert [tep.name for tep in ket_qua] == [
        "h1_pho_bien_theo_the_loai.png",
        "h2_thoi_luong_hai_giai_doan.png",
        "h3_phan_phoi_hai_moc.png",
        "h4_thoi_luong_theo_thap_ky.png",
    ]
    for tep in ket_qua:
        assert tep.exists()
        assert tep.suffix == ".png"
        assert tep.stat().st_size > 0


def test_ve_bieu_do_bang_rong(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ca bien: bang du lieu rong phai phat LoiDuLieuSpotify."""
    _ghi_cau_hinh_tam(tmp_path, monkeypatch)
    df_rong = _du_lieu_sach_mau().iloc[0:0]
    with pytest.raises(LoiDuLieuSpotify):
        ve_bieu_do(df_rong, tmp_path / "hinh")


def test_ve_bieu_do_thieu_cot_bat_buoc(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ca bien: thieu cot bat buoc phai phat ThieuCotError."""
    _ghi_cau_hinh_tam(tmp_path, monkeypatch)
    df_thieu = _du_lieu_sach_mau().drop(columns=["popularity"])
    with pytest.raises(ThieuCotError):
        ve_bieu_do(df_thieu, tmp_path / "hinh")


def test_ve_bieu_do_cot_toan_gia_tri_thieu(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ca bien: cot popularity toan NaN phai phat LoiDuLieuSpotify."""
    _ghi_cau_hinh_tam(tmp_path, monkeypatch)
    df_nan = _du_lieu_sach_mau()
    df_nan["popularity"] = None
    with pytest.raises(LoiDuLieuSpotify):
        ve_bieu_do(df_nan, tmp_path / "hinh")


def test_ve_bieu_do_khong_sua_dau_vao(tmp_path: Path) -> None:
    """Dam bao BoVeBieuDoSpotify khong lam thay doi DataFrame truyen vao."""
    df_mau = _du_lieu_sach_mau()
    df_ban_dau = df_mau.copy()

    bo_pt = BoPhanTichTheLoai(df_mau, _cau_hinh_mau())
    _ = BoVeBieuDoSpotify(bo_pt, dpi=150).ve_tat_ca(tmp_path / "hinh")
    pd.testing.assert_frame_equal(df_mau, df_ban_dau)


def test_ve_bieu_do_nhom_cao_nhat_thieu_mot_moc(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Nhom cao nhat chi co o mot moc: bo qua nhom do va van xuat du 4 hinh."""
    _ghi_cau_hinh_tam(tmp_path, monkeypatch)
    df_thieu_moc = pd.DataFrame(
        {
            "nam_phat_hanh": [1972, 1975, 2015, 2018],
            "the_loai_chinh": ["Pop", "Pop", "Pop", "Rock"],
            "popularity": [50, 60, 45, 90],
            "duration_ms": [240000, 230000, 190000, 200000],
        }
    )
    ket_qua = ve_bieu_do(df_thieu_moc, tmp_path / "hinh")
    assert len(ket_qua) == 4
    assert all(tep.exists() and tep.stat().st_size > 0 for tep in ket_qua)


def test_ve_bieu_do_khong_nhom_nao_du_hai_moc(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ca bien: khong nhom nao co du lieu o ca hai moc van ve du 4 hinh, khong phat loi."""
    _ghi_cau_hinh_tam(tmp_path, monkeypatch)
    df_lech_moc = pd.DataFrame(
        {
            "nam_phat_hanh": [1975, 2015],
            "the_loai_chinh": ["Pop", "Rock"],
            "popularity": [60, 75],
            "duration_ms": [210000, 190000],
        }
    )
    ket_qua = ve_bieu_do(df_lech_moc, tmp_path / "hinh")
    assert len(ket_qua) == 4
    assert all(tep.exists() for tep in ket_qua)


def test_ve_bieu_do_ten_tep_lay_tu_cau_hinh(tmp_path: Path) -> None:
    """Ten tep hinh lay tu cau hinh bieu_do.ten_tep, khong viet co dinh."""
    cau_hinh = _cau_hinh_mau()
    cau_hinh["bieu_do"]["ten_tep"] = {"pho_bien_theo_the_loai": "hinh_mot.png"}
    bo_pt = BoPhanTichTheLoai(_du_lieu_sach_mau(), cau_hinh)
    ket_qua = BoVeBieuDoSpotify.tu_cau_hinh(bo_pt, cau_hinh).ve_tat_ca(tmp_path)
    assert ket_qua[0].name == "hinh_mot.png"
