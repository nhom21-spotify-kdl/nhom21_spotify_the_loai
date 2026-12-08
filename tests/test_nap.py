"""Kiem thu cac lop va ham nap du lieu."""

import sys
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC / "src"))

from spotify_the_loai.cau_hinh import doc_cau_hinh
from spotify_the_loai.lop_co_so import (
    BoNapNguon,
    LoiCauHinhError,
    LoiDuLieuSpotify,
    ThieuCotError,
)
from spotify_the_loai.nap import (
    NapArtistsCsv,
    NapTracksCsv,
    nap_du_lieu,
    nap_theo_cau_hinh,
)

CAU_HINH_MAU = {
    "duong_dan": {
        "tracks_tho": "data/raw/tracks.csv",
        "artists_tho": "data/raw/artists.csv",
    },
    "cot_bat_buoc": {
        "tracks": ["id", "name"],
        "artists": ["id", "genres"],
    },
}


# ---------- NapTracksCsv ----------


def test_nap_tracks_binh_thuong(tmp_path):
    duong_dan = tmp_path / "tracks.csv"
    # Tep co id va name, co 2 bai hat -> bang doc ra phai co 2 dong
    duong_dan.write_text("id,name\nid_1,Bai_hat_1\nid_2,Bai_hat_2\n", encoding="utf-8")

    bang = NapTracksCsv(duong_dan, ["id", "name"]).doc_du_lieu()

    if len(bang) != 2:
        raise AssertionError("Bang phai co 2 dong")


def test_nap_tracks_thieu_cot_bat_buoc(tmp_path):
    duong_dan = tmp_path / "tracks.csv"
    # Tep co id va name, nhung ta doi them cot popularity -> ThieuCotError
    duong_dan.write_text("id,name\nid_1,Bai_hat_1\nid_2,Bai_hat_2\n", encoding="utf-8")

    with pytest.raises(ThieuCotError):
        NapTracksCsv(duong_dan, ["id", "popularity"]).doc_du_lieu()


def test_nap_tracks_tep_khong_ton_tai(tmp_path):
    # Tep khong duoc tao nen khong ton tai -> LoiDuLieuSpotify
    duong_dan = tmp_path / "tracks.csv"

    with pytest.raises(LoiDuLieuSpotify):
        NapTracksCsv(duong_dan, ["id"]).doc_du_lieu()


def test_nap_tracks_bang_rong(tmp_path):
    duong_dan = tmp_path / "tracks.csv"
    # Tep chi co dong tieu de id va name, khong co bai hat nao -> LoiDuLieuSpotify
    duong_dan.write_text("id,name\n", encoding="utf-8")

    with pytest.raises(LoiDuLieuSpotify):
        NapTracksCsv(duong_dan, ["id", "name"]).doc_du_lieu()


def test_nap_tracks_tep_rong_hoan_toan(tmp_path):
    duong_dan = tmp_path / "tracks.csv"
    # Tep 0 byte, khong co dong tieu de -> LoiDuLieuSpotify
    duong_dan.write_text("", encoding="utf-8")

    with pytest.raises(LoiDuLieuSpotify):
        NapTracksCsv(duong_dan, ["id"]).doc_du_lieu()


def test_nap_tracks_cot_toan_gia_tri_thieu(tmp_path):
    duong_dan = tmp_path / "tracks.csv"
    # Cot id bo trong o moi dong -> LoiDuLieuSpotify
    duong_dan.write_text("id,name\n,Bai_hat_1\n,Bai_hat_2\n", encoding="utf-8")

    with pytest.raises(LoiDuLieuSpotify):
        NapTracksCsv(duong_dan, ["id", "name"]).doc_du_lieu()


def test_nap_tracks_ngay_phat_hanh_dang_chuoi(tmp_path):
    duong_dan = tmp_path / "tracks.csv"
    # release_date lan nam va ngay day du, phai giu nguyen dinh dang chuoi
    duong_dan.write_text("id,release_date\nid_1,1975\nid_2,1980-05-01\n", encoding="utf-8")

    bang = NapTracksCsv(duong_dan, ["id", "release_date"]).doc_du_lieu()

    if bang["release_date"].tolist() != ["1975", "1980-05-01"]:
        raise AssertionError("release_date phai la chuoi nguyen ban")


# ---------- NapArtistsCsv ----------


def test_nap_artists_binh_thuong(tmp_path):
    duong_dan = tmp_path / "artists.csv"
    # Tep co id va genres, co 2 nghe si -> bang doc ra phai co 2 dong
    duong_dan.write_text("id,genres\nid_1,pop\nid_2,rock\n", encoding="utf-8")

    bang = NapArtistsCsv(duong_dan, ["id", "genres"]).doc_du_lieu()

    if len(bang) != 2:
        raise AssertionError("Bang phai co 2 dong")


def test_nap_artists_thieu_cot_bat_buoc(tmp_path):
    duong_dan = tmp_path / "artists.csv"
    # Tep co id va name, nhung ta doi them cot genres -> ThieuCotError
    duong_dan.write_text("id,name\nid_1,Nghe_si_1\nid_2,Nghe_si_2\n", encoding="utf-8")

    with pytest.raises(ThieuCotError):
        NapArtistsCsv(duong_dan, ["id", "genres"]).doc_du_lieu()


def test_nap_artists_tep_khong_ton_tai(tmp_path):
    # Tep khong duoc tao nen khong ton tai -> LoiDuLieuSpotify
    duong_dan = tmp_path / "artists.csv"

    with pytest.raises(LoiDuLieuSpotify):
        NapArtistsCsv(duong_dan, ["id"]).doc_du_lieu()


def test_nap_artists_bang_rong(tmp_path):
    duong_dan = tmp_path / "artists.csv"
    # Tep chi co dong tieu de id va genres, khong co nghe si nao -> LoiDuLieuSpotify
    duong_dan.write_text("id,genres\n", encoding="utf-8")

    with pytest.raises(LoiDuLieuSpotify):
        NapArtistsCsv(duong_dan, ["id", "genres"]).doc_du_lieu()


def test_nap_artists_cot_toan_gia_tri_thieu(tmp_path):
    duong_dan = tmp_path / "artists.csv"
    # Cot genres bo trong o moi dong -> LoiDuLieuSpotify
    duong_dan.write_text("id,genres\nid_1,\nid_2,\n", encoding="utf-8")

    with pytest.raises(LoiDuLieuSpotify):
        NapArtistsCsv(duong_dan, ["id", "genres"]).doc_du_lieu()


def test_nap_artists_id_nghe_si_dang_chuoi(tmp_path):
    duong_dan = tmp_path / "artists.csv"
    # Ma id 001 khong duoc bi doc thanh so 1, phai giu nguyen dang chuoi
    duong_dan.write_text("id,genres\n001,pop\n", encoding="utf-8")

    bang = NapArtistsCsv(duong_dan, ["id", "genres"]).doc_du_lieu()

    if bang["id"].tolist() != ["001"]:
        raise AssertionError("id phai giu nguyen chuoi 001")


# ---------- BoNapNguon ----------


def test_bo_nap_nguon_khong_tao_truc_tiep():
    # BoNapNguon la lop truu tuong nen tao truc tiep phai bao TypeError
    with pytest.raises(TypeError):
        BoNapNguon("tracks.csv", ["id"])


# ---------- nap_theo_cau_hinh ----------


def test_nap_theo_cau_hinh_chon_lop_tracks(tmp_path):
    duong_dan = tmp_path / "tracks.csv"
    # Ten tep khop tracks_tho trong cau hinh mau -> doc bang tracks, 1 dong
    duong_dan.write_text("id,name\nid_1,Bai_hat_1\n", encoding="utf-8")

    bang = nap_theo_cau_hinh(duong_dan, CAU_HINH_MAU)

    if len(bang) != 1:
        raise AssertionError("Bang phai co 1 dong")


def test_nap_theo_cau_hinh_chon_lop_artists(tmp_path):
    duong_dan = tmp_path / "artists.csv"
    # Ten tep khop artists_tho trong cau hinh mau -> doc bang artists, 1 dong
    duong_dan.write_text("id,genres\nid_1,pop\n", encoding="utf-8")

    bang = nap_theo_cau_hinh(duong_dan, CAU_HINH_MAU)

    if len(bang) != 1:
        raise AssertionError("Bang phai co 1 dong")


def test_nap_theo_cau_hinh_ten_tep_khong_khop(tmp_path):
    # Ten tep khong khop nguon nao trong cau hinh mau -> LoiCauHinhError
    duong_dan = tmp_path / "nguon_khac.csv"

    with pytest.raises(LoiCauHinhError):
        nap_theo_cau_hinh(duong_dan, CAU_HINH_MAU)


# ---------- nap_du_lieu (doc cau_hinh.yaml that, chay pytest tu thu muc goc) ----------


def test_nap_du_lieu_binh_thuong(tmp_path):
    duong_dan = tmp_path / "tracks.csv"
    # Tep co du 6 cot bat buoc cua tracks trong cau_hinh.yaml, 1 bai hat -> bang co 1 dong
    duong_dan.write_text(
        "id,name,popularity,duration_ms,id_artists,release_date\n"
        "id_1,Bai_hat_1,60,210000,['id_Nghe_si_1'],1975\n",
        encoding="utf-8",
    )

    bang = nap_du_lieu(duong_dan)

    if len(bang) != 1:
        raise AssertionError("Bang phai co 1 dong")


def test_nap_du_lieu_thieu_cot_bat_buoc(tmp_path):
    duong_dan = tmp_path / "tracks.csv"
    # Tep chi co cot id, thieu cac cot bat buoc khac
    duong_dan.write_text("id\nid_1\n", encoding="utf-8")

    with pytest.raises(ThieuCotError):
        nap_du_lieu(duong_dan)


def test_nap_du_lieu_tep_khong_ton_tai(tmp_path):
    # Ten tep khop cau hinh nhung tep khong duoc tao -> LoiDuLieuSpotify
    duong_dan = tmp_path / "tracks.csv"

    with pytest.raises(LoiDuLieuSpotify):
        nap_du_lieu(duong_dan)


def test_nap_du_lieu_ten_tep_khong_khop(tmp_path):
    # Ten tep khong khop nguon nao trong cau_hinh.yaml -> LoiCauHinhError
    duong_dan = tmp_path / "nguon_khac.csv"

    with pytest.raises(LoiCauHinhError):
        nap_du_lieu(duong_dan)


# ---------- doc_cau_hinh ----------


def test_doc_cau_hinh_binh_thuong():
    # Doc cau_hinh.yaml that cua du an, phai co nhom duong_dan
    cau_hinh = doc_cau_hinh(GOC / "cau_hinh.yaml")

    if "duong_dan" not in cau_hinh:
        raise AssertionError("Cau hinh phai co nhom duong_dan")


def test_doc_cau_hinh_tep_khong_ton_tai(tmp_path):
    # Tep cau hinh khong duoc tao -> LoiCauHinhError
    with pytest.raises(LoiCauHinhError):
        doc_cau_hinh(tmp_path / "khong_co.yaml")


def test_doc_cau_hinh_thieu_khoa(tmp_path):
    duong_dan = tmp_path / "cau_hinh.yaml"
    # Tep chi co nhom du_an, thieu cac nhom bat buoc khac -> LoiCauHinhError
    duong_dan.write_text("du_an:\n  seed: 42\n", encoding="utf-8")

    with pytest.raises(LoiCauHinhError):
        doc_cau_hinh(duong_dan)


def test_doc_cau_hinh_tep_rong(tmp_path):
    duong_dan = tmp_path / "cau_hinh.yaml"
    # Tep rong khong phai tu dien -> LoiCauHinhError
    duong_dan.write_text("", encoding="utf-8")

    with pytest.raises(LoiCauHinhError):
        doc_cau_hinh(duong_dan)