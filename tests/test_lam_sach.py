"""Kiem thu mo-dun lam_sach."""

import sys
from pathlib import Path

import pandas as pd
import pytest

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC / "src"))

from spotify_the_loai.lam_sach import (  # noqa: E402
    BoLamSachSpotify,
    lam_sach,
    thong_ke_lam_sach,
)
from spotify_the_loai.lop_co_so import (  # noqa: E402
    LoiCauHinhError,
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
    
def test_khong_sua_df_goc_va_goi_hai_lan_giong_nhau(bo):
    df = pd.read_csv(MAU / "lam_sach_mau.csv")
    goc = df.copy()
    kq1 = bo.lam_sach(df)
    kq2 = bo.lam_sach(df)
    pd.testing.assert_frame_equal(df, goc)
    pd.testing.assert_frame_equal(kq1, kq2)
    pd.testing.assert_frame_equal(bo.lam_sach(kq1), kq1)


def test_bat_bien_thong_ke_khop_dap_so_tinh_tay(bo):
    truoc = pd.read_csv(MAU / "lam_sach_mau.csv")
    sau = bo.lam_sach(truoc)
    assert sau["id"].tolist() == ["t01", "t02", "t03", "t10", "t11"]
    assert sau["nam_phat_hanh"].tolist() == [1975, 1978, 2015, 2016, 2018]
    assert sau["the_loai_chinh"].tolist() == [
        "Pop", "Rock", "Pop", "Khac", "Hip-Hop/Rap"]
    assert bo.thong_ke_lam_sach(truoc, sau) == {
        "gia_tri_thieu": {"truoc": 2, "sau": 0},
        "ban_ghi_trung": {"truoc": 1, "sau": 0},
        "kieu_sai": {"truoc": 2, "sau": 0},
        "danh_muc_chuan_hoa": {
            "truoc": ["Hip-Hop/Rap", "Jazz/Blues", "Khac", "Latin", "Pop",
                      "Rock", "pop"],
            "sau": ["Hip-Hop/Rap", "Khac", "Pop", "Rock"],
        },
    }


def test_thong_ke_dung_4_khoa(bo):
    df = pd.read_csv(MAU / "lam_sach_mau.csv")
    thong_ke = bo.thong_ke_lam_sach(df, bo.lam_sach(df))
    assert set(thong_ke) == {
        "gia_tri_thieu", "ban_ghi_trung", "kieu_sai", "danh_muc_chuan_hoa"}
    
def test_ngay_lan_ba_dang_ra_cung_mot_nam():
    trich = BoLamSachSpotify.trich_nam
    assert trich("1999") == 1999
    assert trich("1999-05") == 1999
    assert trich("1999-05-01") == 1999
    assert trich("abc") is None
    assert trich("") is None
    assert trich(None) is None


def test_tach_chuoi_list():
    tach = BoLamSachSpotify.tach_chuoi_list
    assert tach("['a', 'b']") == ["a", "b"]
    assert tach("[]") == []
    assert tach(None) == []
    assert tach("abc") == []
    assert tach("['x', '']") == ["x"]
    
def test_cau_hinh_khong_hop_le():
    with pytest.raises(LoiCauHinhError):
        BoLamSachSpotify({})
    with pytest.raises(LoiCauHinhError):
        BoLamSachSpotify("khong phai dict")


def test_doi_cau_hinh_thi_ket_qua_doi_theo():
    df = pd.read_csv(MAU / "lam_sach_mau.csv")
    cau_hinh_moi = {
        "nhom_the_loai": {**CAU_HINH["nhom_the_loai"], "Latin": ["latin"]},
        "quy_tac_hop_nhat": CAU_HINH["quy_tac_hop_nhat"],
    }
    kq_cu = BoLamSachSpotify(CAU_HINH).lam_sach(df)
    kq_moi = BoLamSachSpotify(cau_hinh_moi).lam_sach(df)
    assert kq_cu.loc[kq_cu["id"] == "t10", "the_loai_chinh"].iloc[0] == "Khac"
    assert kq_moi.loc[kq_moi["id"] == "t10", "the_loai_chinh"].iloc[0] == "Latin"
    
def test_ham_vo_mong_giong_lop(bo):
    df = pd.read_csv(MAU / "lam_sach_mau.csv")
    kq = lam_sach(df, CAU_HINH)
    pd.testing.assert_frame_equal(kq, bo.lam_sach(df))
    assert thong_ke_lam_sach(df, kq) == thong_ke_lam_sach(df, kq, CAU_HINH)
    assert set(thong_ke_lam_sach(df, kq)) == {
        "gia_tri_thieu", "ban_ghi_trung", "kieu_sai", "danh_muc_chuan_hoa"}
    
def test_lam_sach_mot_tham_so_giu_nguyen_nhan():
    df = pd.read_csv(MAU / "lam_sach_mau.csv")
    kq = lam_sach(df)
    assert kq["id"].tolist() == ["t01", "t02", "t03", "t10", "t11"]
    assert kq["the_loai_chinh"].tolist() == [
        "Pop", "Rock", "pop", "Latin", "Hip-Hop/Rap"]