"""Kiem thu don vi cho mo-dun hop_nhat (BoHopNhatSpotify)."""

import logging
import sys
from pathlib import Path

import pandas as pd
import pytest
import yaml

GOC_DU_AN = Path(__file__).resolve().parent.parent
SRC_DIR = GOC_DU_AN / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from spotify_the_loai.hop_nhat import BoHopNhatSpotify  # noqa: E402
from spotify_the_loai.lop_co_so import (  # noqa: E402
    LoiCauHinhError,
    LoiDuLieuSpotify,
    ThieuCotError,
)

DU_LIEU_MAU = GOC_DU_AN / "tests" / "du_lieu_mau"


@pytest.fixture()
def cau_hinh_mau() -> dict:
    """Doc cau hinh tu cau_hinh.yaml de dung chung cho cac ca kiem thu."""
    with open(GOC_DU_AN / "cau_hinh.yaml", "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


@pytest.fixture()
def du_lieu_mau() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Doc hai bang du lieu mau nho trong tests/du_lieu_mau/."""
    tracks = pd.read_csv(DU_LIEU_MAU / "tracks_mau.csv")
    artists = pd.read_csv(DU_LIEU_MAU / "artists_mau.csv")
    return tracks, artists


def test_hop_nhat_du_lieu_mau(
    cau_hinh_mau: dict, du_lieu_mau: tuple[pd.DataFrame, pd.DataFrame]
) -> None:
    """Kiem tra hop nhat du lieu mau: giu du so dong, gan dung the_loai_chinh."""
    tracks_df, artists_df = du_lieu_mau
    bo_hop_nhat = BoHopNhatSpotify(cau_hinh_mau)

    ket_qua = bo_hop_nhat.hop_nhat(tracks_df, artists_df)

    assert len(ket_qua) == 11
    assert "the_loai_chinh" in ket_qua.columns
    assert "id_nghe_si_chinh" in ket_qua.columns

    anh_xa = dict(zip(ket_qua["id"], ket_qua["the_loai_chinh"]))
    assert anh_xa["trk_01"] == "Pop"
    assert anh_xa["trk_02"] == "Rock"
    assert anh_xa["trk_03"] == "Pop"
    assert anh_xa["trk_04"] == "Hip-Hop/Rap"
    assert anh_xa["trk_05"] == "Electronic/Dance"
    assert anh_xa["trk_06"] == "Jazz/Blues"
    assert anh_xa["trk_07"] == "Classical/Soundtrack"
    assert anh_xa["trk_08"] == "Khac"
    assert anh_xa["trk_09"] == "Khac"
    assert anh_xa["trk_10"] == "Khac"
    assert anh_xa["trk_11"] == "Khac"

    assert bo_hop_nhat.thong_ke_khop == {
        "tong_bai_hat": 11,
        "khop_nghe_si": 9,
        "khong_khop_nghe_si": 2,
    }


def test_hop_nhat_khong_sua_dau_vao(
    cau_hinh_mau: dict, du_lieu_mau: tuple[pd.DataFrame, pd.DataFrame]
) -> None:
    """Dam bao hop_nhat khong lam thay doi DataFrame goc truyen vao."""
    tracks_df, artists_df = du_lieu_mau
    tracks_ban_dau = tracks_df.copy()
    artists_ban_dau = artists_df.copy()

    bo_hop_nhat = BoHopNhatSpotify(cau_hinh_mau)
    _ = bo_hop_nhat.hop_nhat(tracks_df, artists_df)

    pd.testing.assert_frame_equal(tracks_df, tracks_ban_dau)
    pd.testing.assert_frame_equal(artists_df, artists_ban_dau)


def test_hop_nhat_bang_rong(
    cau_hinh_mau: dict, du_lieu_mau: tuple[pd.DataFrame, pd.DataFrame]
) -> None:
    """Ca bien: bang tracks hoac artists rong phai phat LoiDuLieuSpotify."""
    tracks_df, artists_df = du_lieu_mau
    bo_hop_nhat = BoHopNhatSpotify(cau_hinh_mau)

    with pytest.raises(LoiDuLieuSpotify):
        bo_hop_nhat.hop_nhat(tracks_df.iloc[0:0], artists_df)

    with pytest.raises(LoiDuLieuSpotify):
        bo_hop_nhat.hop_nhat(tracks_df, artists_df.iloc[0:0])


def test_hop_nhat_thieu_cot_bat_buoc(
    cau_hinh_mau: dict, du_lieu_mau: tuple[pd.DataFrame, pd.DataFrame]
) -> None:
    """Ca bien: thieu cot bat buoc phai phat ThieuCotError."""
    tracks_df, artists_df = du_lieu_mau
    bo_hop_nhat = BoHopNhatSpotify(cau_hinh_mau)

    with pytest.raises(ThieuCotError):
        bo_hop_nhat.hop_nhat(tracks_df.drop(columns=["id_artists"]), artists_df)

    with pytest.raises(ThieuCotError):
        bo_hop_nhat.hop_nhat(tracks_df, artists_df.drop(columns=["genres"]))


def test_hop_nhat_cau_hinh_thieu_khoa() -> None:
    """Ca bien: cau hinh thieu muc bat buoc phai phat LoiCauHinhError."""
    with pytest.raises(LoiCauHinhError):
        BoHopNhatSpotify({"du_an": {"nhom": "21"}})


def test_tach_nghe_si_dau_tien_chuoi_hong_hoac_rong() -> None:
    """Kiem tra ham tinh tach_nghe_si_dau_tien voi cac gia tri hop le va loi."""
    assert BoHopNhatSpotify.tach_nghe_si_dau_tien("['art_1', 'art_2']") == "art_1"
    assert BoHopNhatSpotify.tach_nghe_si_dau_tien("[]") is None
    assert BoHopNhatSpotify.tach_nghe_si_dau_tien(None) is None
    assert BoHopNhatSpotify.tach_nghe_si_dau_tien(float("nan")) is None
    assert BoHopNhatSpotify.tach_nghe_si_dau_tien("khong_phai_list") is None


def test_hop_nhat_trung_id_nghe_si(
    cau_hinh_mau: dict, du_lieu_mau: tuple[pd.DataFrame, pd.DataFrame]
) -> None:
    """Ca bien: bang artists bi trung id van khong lam nhan doi so dong tracks."""
    tracks_df, artists_df = du_lieu_mau
    artists_trung = pd.concat([artists_df, artists_df.iloc[[0]]], ignore_index=True)

    bo_hop_nhat = BoHopNhatSpotify(cau_hinh_mau)
    ket_qua = bo_hop_nhat.hop_nhat(tracks_df, artists_trung)

    assert len(ket_qua) == len(tracks_df)


def test_hop_nhat_cot_toan_gia_tri_thieu(
    cau_hinh_mau: dict, du_lieu_mau: tuple[pd.DataFrame, pd.DataFrame]
) -> None:
    """Ca bien: cot id_artists hoac genres toan NaN van khong gay loi va gan Khac."""
    tracks_df, artists_df = du_lieu_mau
    bo_hop_nhat = BoHopNhatSpotify(cau_hinh_mau)

    tracks_thieu = tracks_df.copy()
    tracks_thieu["id_artists"] = None
    kq_thieu_tracks = bo_hop_nhat.hop_nhat(tracks_thieu, artists_df)
    assert (kq_thieu_tracks["the_loai_chinh"] == "Khac").all()
    assert bo_hop_nhat.thong_ke_khop["khop_nghe_si"] == 0

    artists_thieu = artists_df.copy()
    artists_thieu["genres"] = None
    kq_thieu_artists = bo_hop_nhat.hop_nhat(tracks_df, artists_thieu)
    assert (kq_thieu_artists["the_loai_chinh"] == "Khac").all()


def test_hop_nhat_cau_hinh_cach_lay_nghe_si_khong_hop_le(cau_hinh_mau: dict) -> None:
    """Ca bien: cach_lay_nghe_si khong ho tro phai phat LoiCauHinhError."""
    cau_hinh_sai = dict(cau_hinh_mau)
    cau_hinh_sai["quy_tac_hop_nhat"] = {"cach_lay_nghe_si": "khong_hop_le"}
    with pytest.raises(LoiCauHinhError):
        BoHopNhatSpotify(cau_hinh_sai)


def test_phan_loai_the_loai_tu_khoa_rap_trong_tu_khac(cau_hinh_mau: dict) -> None:
    """The loai chua chuoi 'rap' ben trong mot tu khac khong bi xep vao Hip-Hop/Rap."""
    bo_hop_nhat = BoHopNhatSpotify(cau_hinh_mau)
    assert bo_hop_nhat.phan_loai_the_loai("['grand rapids indie']") == "Khac"
    assert bo_hop_nhat.phan_loai_the_loai("['musica rapa nui']") == "Khac"
    assert bo_hop_nhat.phan_loai_the_loai("['therapy']") == "Khac"
    assert bo_hop_nhat.phan_loai_the_loai("['jazz vibraphone']") == "Jazz/Blues"
    assert bo_hop_nhat.phan_loai_the_loai("['j-rap']") == "Hip-Hop/Rap"
    assert bo_hop_nhat.phan_loai_the_loai("['gangsta rap']") == "Hip-Hop/Rap"


def test_hop_nhat_ghi_nhat_ky_khong_khop(
    cau_hinh_mau: dict,
    du_lieu_mau: tuple[pd.DataFrame, pd.DataFrame],
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Dam bao hop_nhat ghi log so bai hat khong khop khoa nghe si."""
    tracks_df, artists_df = du_lieu_mau
    bo_hop_nhat = BoHopNhatSpotify(cau_hinh_mau)
    with caplog.at_level(logging.INFO):
        _ = bo_hop_nhat.hop_nhat(tracks_df, artists_df)
    assert "khong_khop=2" in caplog.text


def test_phan_loai_the_loai_khop_theo_ranh_gioi_tu(cau_hinh_mau: dict) -> None:
    """Tu khoa khop theo ranh gioi tu: 'dancehall', 'piedmont blues' khong bi bat nham."""
    bo = BoHopNhatSpotify(cau_hinh_mau)
    assert bo.phan_loai_the_loai("['dancehall']") == "Khac"
    assert bo.phan_loai_the_loai("['piedmont blues']") == "Jazz/Blues"
    assert bo.phan_loai_the_loai("['barockinterpreten']") == "Khac"
    assert bo.phan_loai_the_loai("['k-pop']") == "Pop"


def test_phan_loai_the_loai_chon_nhom_da_so(cau_hinh_mau: dict) -> None:
    """Nghe si co nhieu the loai hip hop hon pop thi thuoc Hip-Hop/Rap; hoa thi theo thu tu."""
    bo = BoHopNhatSpotify(cau_hinh_mau)
    assert bo.phan_loai_the_loai("['hip hop', 'pop rap', 'rap', 'trap']") == "Hip-Hop/Rap"
    assert bo.phan_loai_the_loai("['dance pop', 'pop']") == "Pop"
    # Hoa 1-1: Pop khai bao truoc Rock trong cau_hinh.yaml
    assert bo.phan_loai_the_loai("['pop rock']") == "Pop"
