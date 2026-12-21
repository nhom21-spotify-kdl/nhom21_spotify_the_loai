"""Kiem thu don vi cho mo-dun phan_tich.py"""

import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
if str(GOC / "src") not in sys.path:
    sys.path.insert(0, str(GOC / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import pytest  # noqa: E402
import yaml  # noqa: E402

from spotify_the_loai.lop_co_so import (  # noqa: E402
    LoiCauHinhError,
    LoiDuLieuSpotify,
    ThieuCotError,
)
from spotify_the_loai.phan_tich import (  # noqa: E402
    BoLocDuLieu,
    BoPhanTichTheLoai,
    PhanTichDoPhoBien,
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


def _du_lieu_mau() -> pd.DataFrame:
    """Tao bang du lieu mau nho da biet truoc dap so tinh tay."""
    return pd.DataFrame(
        {
            "nam_phat_hanh": [1970, 1970, 2020, 2020, 1970, 2020, 2020],
            "the_loai_chinh": ["pop", "rock", "pop", "rock", "pop", "rock", "Khac"],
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

    # rock: diem 60, 74, 70 -> trung vi 70; pop: 50, 82, 54 -> trung vi 54
    assert tom_tat["nhom_pho_bien_nhat"] == "rock"
    assert tom_tat["nhom_it_pho_bien_nhat"] == "pop"
    assert np.isclose(tom_tat["chenh_lech_do_pho_bien"], 16.0)
    # rock: 1970 -> 4.5 phut, 2020 -> trung vi (210000, 195000) = 3.375 phut -> -25%
    assert tom_tat["thoi_luong_moc_dau_nhom_cao_nhat_phut"] == 4.5
    assert tom_tat["thoi_luong_moc_cuoi_nhom_cao_nhat_phut"] == 3.375
    assert tom_tat["phan_tram_thay_doi_nhom_cao_nhat"] == -25.0


def test_tra_loi_cau_hoi_khong_sua_df_goc(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Kiem tra goi tra_loi_cau_hoi khong lam thay doi DataFrame dau vao."""
    _ghi_cau_hinh_tam(tmp_path, monkeypatch)
    df_goc = _du_lieu_mau()
    ban_sao = df_goc.copy()
    _ = tra_loi_cau_hoi(df_goc)
    pd.testing.assert_frame_equal(df_goc, ban_sao)


def test_tinh_bien_dong_hai_moc_ca_thuong() -> None:
    """Kiem tra gia tri tinh tay bang bien dong thoi luong giua hai moc thoi gian."""
    bo_phan_tich = BoPhanTichTheLoai(_du_lieu_mau(), _cau_hinh_mau())
    bang_bien_dong = bo_phan_tich.tinh_bien_dong_hai_moc().set_index(
        "the_loai_chinh"
    )

    assert set(bang_bien_dong.index) == {"pop", "rock"}
    # pop: moc dau trung vi 230000 ms (3.833333 phut), moc cuoi 180000 ms (3.0 phut) -> -21.73913%
    ky_vong = (3.0 - 230 / 60) / (230 / 60) * 100
    assert np.isclose(bang_bien_dong.loc["pop", "phan_tram_thay_doi"], ky_vong)
    # rock: moc dau trung vi 270000 ms (4.5 phut), moc cuoi 202500 ms (3.375 phut) -> -25.0%
    assert np.isclose(bang_bien_dong.loc["rock", "phan_tram_thay_doi"], -25.0)


def test_phan_phoi_hai_moc_co_cot_the_loai() -> None:
    """Bang phan phoi hai moc phai co ca cot the loai de ve theo tung nhom."""
    bang = BoPhanTichTheLoai(_du_lieu_mau(), _cau_hinh_mau()).phan_phoi_hai_moc
    assert list(bang.columns) == ["moc", "the_loai_chinh", "thoi_luong_phut"]
    assert set(bang["the_loai_chinh"]) == {"pop", "rock"}
    assert len(bang) == 6


def test_bang_thap_ky_gom_nhom_dung_thu_tu() -> None:
    """Kiem tra gom nhom theo thap ky va thu tu sap xep [the_loai_chinh, thap_ky]."""
    bo_phan_tich = BoPhanTichTheLoai(_du_lieu_mau(), _cau_hinh_mau())
    bang_tk = bo_phan_tich.bang_thap_ky

    assert list(bang_tk["thap_ky"]) == [1970, 2020, 1970, 2020]
    assert list(bang_tk["the_loai_chinh"]) == ["pop", "pop", "rock", "rock"]
    assert list(bang_tk["so_bai_hat"]) == [2, 1, 1, 2]


def test_tu_cau_hinh_khoang_nam_sai_bao_loi() -> None:
    """Kiem tra nem LoiCauHinhError khi nam_bat_dau > nam_ket_thuc trong cau hinh."""
    cau_hinh = _cau_hinh_mau()
    cau_hinh["loc_thoi_gian"]["nam_bat_dau"] = 2020
    cau_hinh["loc_thoi_gian"]["nam_ket_thuc"] = 1970
    with pytest.raises(LoiCauHinhError):
        BoLocDuLieu.tu_cau_hinh(cau_hinh)


def test_tong_hop_theo_so_bai_toi_thieu_nho_hon_mot() -> None:
    """Kiem tra nem LoiCauHinhError khi so_bai_toi_thieu < 1."""
    df_loc = BoLocDuLieu(1970, 2020, ["Khac"]).ap_dung(_du_lieu_mau())
    with pytest.raises(LoiCauHinhError):
        PhanTichDoPhoBien(df_loc, so_bai_toi_thieu=0)


def test_tinh_bien_dong_hai_moc_khong_giao_nhau() -> None:
    """Kiem tra nem LoiDuLieuSpotify khi khong co the loai nao xuat hien o ca hai moc."""
    df_lech_moc = pd.DataFrame(
        {
            "nam_phat_hanh": [1975, 2015],
            "the_loai_chinh": ["pop", "rock"],
            "popularity": [60, 75],
            "duration_ms": [210000, 190000],
        }
    )
    bo = BoPhanTichTheLoai(df_lech_moc, _cau_hinh_mau())
    with pytest.raises(LoiDuLieuSpotify):
        bo.tinh_bien_dong_hai_moc()
    # Thuoc tinh bang_bien_dong khong phat loi ma tra ve bang rong du cot
    assert bo.bang_bien_dong.empty
    assert "phan_tram_thay_doi" in bo.bang_bien_dong.columns
    tom_tat = bo.phan_tich_tong_hop()
    assert tom_tat["phan_tram_thay_doi_nhom_cao_nhat"] == "khong_du_du_lieu_o_ca_hai_moc"


def test_tra_loi_cau_hoi_bang_rong(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Bang rong phai phat LoiDuLieuSpotify."""
    _ghi_cau_hinh_tam(tmp_path, monkeypatch)
    with pytest.raises(LoiDuLieuSpotify):
        tra_loi_cau_hoi(_du_lieu_mau().iloc[0:0])


def test_tra_loi_cau_hoi_dong_hang(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Hai nhom cung diem phai duoc liet ke du."""
    _ghi_cau_hinh_tam(tmp_path, monkeypatch)
    tom_tat = tra_loi_cau_hoi(_du_lieu_mau().assign(popularity=50))
    assert tom_tat["nhom_pho_bien_nhat"] == "pop; rock"
    assert tom_tat["phan_tram_thay_doi_nhom_cao_nhat"] == "pop: -21.74; rock: -25.0"


def test_tra_loi_cau_hoi_nhom_thieu_du_lieu_mot_moc(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Nhom cao nhat chi co o mot moc: ghi khong_du_du_lieu, khong phat loi."""
    _ghi_cau_hinh_tam(tmp_path, monkeypatch)
    df = pd.DataFrame(
        {
            "nam_phat_hanh": [1970, 1970, 2020, 2020],
            "the_loai_chinh": ["pop", "pop", "pop", "rock"],
            "popularity": [50, 60, 40, 90],
            "duration_ms": [240000, 220000, 180000, 200000],
        }
    )
    tom_tat = tra_loi_cau_hoi(df)
    assert tom_tat["nhom_pho_bien_nhat"] == "rock"
    assert tom_tat["phan_tram_thay_doi_nhom_cao_nhat"] == "khong_du_du_lieu_o_ca_hai_moc"
    assert tom_tat["phan_tram_thay_doi_nhom_thap_nhat"] == -21.74


def test_tra_loi_cau_hoi_thieu_cot_bat_buoc(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Thieu cot bat buoc phai phat ThieuCotError."""
    _ghi_cau_hinh_tam(tmp_path, monkeypatch)
    df_thieu = _du_lieu_mau().drop(columns=["popularity"])
    with pytest.raises(ThieuCotError):
        tra_loi_cau_hoi(df_thieu)


def test_tra_loi_cau_hoi_cot_toan_gia_tri_thieu(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Cot bat buoc toan NaN phai phat LoiDuLieuSpotify."""
    _ghi_cau_hinh_tam(tmp_path, monkeypatch)
    df_nan = _du_lieu_mau()
    df_nan["popularity"] = np.nan
    with pytest.raises(LoiDuLieuSpotify):
        tra_loi_cau_hoi(df_nan)
