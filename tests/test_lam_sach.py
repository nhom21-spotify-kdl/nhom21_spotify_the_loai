"""Kiem thu mo-dun lam_sach."""

import sys
from pathlib import Path

import pandas as pd
import pytest

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC / "src"))

from spotify_the_loai.lam_sach import BoLamSachSpotify  # noqa: E402
from spotify_the_loai.lop_co_so import (  # noqa: E402
    LoiDuLieuSpotify,
    ThieuCotError,
)

MAU = Path(__file__).parent / "du_lieu_mau"
CAU_HINH = {
    "nhom_the_loai": {
        "Pop": ["pop"],
        "Rock": ["rock"],
        "Hip-Hop/Rap": ["hip hop"],
        "Jazz/Blues": ["jazz"],
    },
    "quy_tac_hop_nhat": {"nhan_mac_dinh_thieu_the_loai": "Khac"},
}


@pytest.fixture
def bo():
    """Tao bo lam sach moi cho moi ca kiem thu."""
    return BoLamSachSpotify(CAU_HINH)


def test_ca_thuong(bo):
    df = pd.DataFrame({
        "id": ["a", "b", "c"],
        "release_date": ["1999-05-01", "2005", "2010-03"],
        "popularity": ["50", "60", "70"],
        "duration_ms": [1000, 2000, 3000],
    })
    kq = bo.lam_sach(df)
    assert kq["id"].tolist() == ["a", "b", "c"]
    assert kq["nam_phat_hanh"].tolist() == [1999, 2005, 2010]
    assert pd.api.types.is_numeric_dtype(kq["popularity"])
    assert len(bo) == 3


def test_bang_rong(bo):
    rong = pd.DataFrame(columns=["id", "release_date", "popularity", "duration_ms"])
    with pytest.raises(LoiDuLieuSpotify):
        bo.lam_sach(rong)


def test_thieu_cot_bat_buoc(bo):
    with pytest.raises(ThieuCotError):
        bo.lam_sach(pd.DataFrame({"id": ["a"], "release_date": ["2000"]}))


def test_cot_toan_gia_tri_thieu(bo):
    df = pd.DataFrame({
        "id": ["a", "b"],
        "release_date": ["2000", "2001"],
        "popularity": [None, None],
        "duration_ms": [1000, 2000],
    })
    kq = bo.lam_sach(df)
    assert kq.empty
    assert len(bo) == 0