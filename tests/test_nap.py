"""Kiem thu cac lop va ham nap du lieu."""

import sys
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC / "src"))

from spotify_the_loai.cau_hinh import doc_cau_hinh  # noqa: E402
from spotify_the_loai.lop_co_so import (  # noqa: E402
    BoNapNguon,
    LoiCauHinhError,
    LoiDuLieuSpotify,
    ThieuCotError,
)
from spotify_the_loai.nap import (  # noqa: E402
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
    duong_dan.write_text("id,name\nid_1,Bai_hat_1\nid_2,Bai_hat_2\n", encoding="utf-8")

    bang = NapTracksCsv(duong_dan, ["id", "name"]).doc_du_lieu()
    assert len(bang) == 2


def test_nap_tracks_thieu_cot_bat_buoc(tmp_path):
    duong_dan = tmp_path / "tracks.csv"
    duong_dan.write_text("id,name\nid_1,Bai_hat_1\nid_2,Bai_hat_2\n", encoding="utf-8")

    with pytest.raises(ThieuCotError):
        NapTracksCsv(duong_dan, ["id", "popularity"]).doc_du_lieu()


def test_nap_tracks_tep_khong_ton_tai(tmp_path):
    duong_dan = tmp_path / "tracks.csv"

    with pytest.raises(LoiDuLieuSpotify):
        NapTracksCsv(duong_dan, ["id"]).doc_du_lieu()


def test_nap_tracks_bang_rong(tmp_path):
    duong_dan = tmp_path / "tracks.csv"
    duong_dan.write_text("id,name\n", encoding="utf-8")

    with pytest.raises(LoiDuLieuSpotify):
        NapTracksCsv(duong_dan, ["id", "name"]).doc_du_lieu()


def test_nap_tracks_tep_rong_hoan_toan(tmp_path):
    duong_dan = tmp_path / "tracks.csv"
    duong_dan.write_text("", encoding="utf-8")

    with pytest.raises(LoiDuLieuSpotify):
        NapTracksCsv(duong_dan, ["id"]).doc_du_lieu()


def test_nap_tracks_cot_toan_gia_tri_thieu(tmp_path):
    duong_dan = tmp_path / "tracks.csv"
    duong_dan.write_text("id,name\n,Bai_hat_1\n,Bai_hat_2\n", encoding="utf-8")

    with pytest.raises(LoiDuLieuSpotify):
        NapTracksCsv(duong_dan, ["id", "name"]).doc_du_lieu()


def test_nap_tracks_ngay_phat_hanh_dang_chuoi(tmp_path):
    duong_dan = tmp_path / "tracks.csv"
    duong_dan.write_text("id,release_date\nid_1,1975\nid_2,1980-05-01\n", encoding="utf-8")

    bang = NapTracksCsv(duong_dan, ["id", "release_date"]).doc_du_lieu()
    assert bang["release_date"].tolist() == ["1975", "1980-05-01"]


# ---------- NapArtistsCsv ----------


def test_nap_artists_binh_thuong(tmp_path):
    duong_dan = tmp_path / "artists.csv"
    duong_dan.write_text("id,genres\nid_1,pop\nid_2,rock\n", encoding="utf-8")

    bang = NapArtistsCsv(duong_dan, ["id", "genres"]).doc_du_lieu()
    assert len(bang) == 2


def test_nap_artists_thieu_cot_bat_buoc(tmp_path):
    duong_dan = tmp_path / "artists.csv"
    duong_dan.write_text("id,name\nid_1,Nghe_si_1\nid_2,Nghe_si_2\n", encoding="utf-8")

    with pytest.raises(ThieuCotError):
        NapArtistsCsv(duong_dan, ["id", "genres"]).doc_du_lieu()


def test_nap_artists_tep_khong_ton_tai(tmp_path):
    duong_dan = tmp_path / "artists.csv"

    with pytest.raises(LoiDuLieuSpotify):
        NapArtistsCsv(duong_dan, ["id"]).doc_du_lieu()


def test_nap_artists_bang_rong(tmp_path):
    duong_dan = tmp_path / "artists.csv"
    duong_dan.write_text("id,genres\n", encoding="utf-8")

    with pytest.raises(LoiDuLieuSpotify):
        NapArtistsCsv(duong_dan, ["id", "genres"]).doc_du_lieu()


def test_nap_artists_cot_toan_gia_tri_thieu(tmp_path):
    duong_dan = tmp_path / "artists.csv"
    duong_dan.write_text("id,genres\nid_1,\nid_2,\n", encoding="utf-8")

    with pytest.raises(LoiDuLieuSpotify):
        NapArtistsCsv(duong_dan, ["id", "genres"]).doc_du_lieu()


def test_nap_artists_id_nghe_si_dang_chuoi(tmp_path):
    duong_dan = tmp_path / "artists.csv"
    duong_dan.write_text("id,genres\n001,pop\n", encoding="utf-8")

    bang = NapArtistsCsv(duong_dan, ["id", "genres"]).doc_du_lieu()
    assert bang["id"].tolist() == ["001"]


# ---------- BoNapNguon ----------


def test_bo_nap_nguon_khong_tao_truc_tiep():
    with pytest.raises(TypeError):
        BoNapNguon("tracks.csv", ["id"])


# ---------- nap_theo_cau_hinh ----------


def test_nap_theo_cau_hinh_chon_lop_tracks(tmp_path):
    duong_dan = tmp_path / "tracks.csv"
    duong_dan.write_text("id,name\nid_1,Bai_hat_1\n", encoding="utf-8")

    bang = nap_theo_cau_hinh(duong_dan, CAU_HINH_MAU)
    assert len(bang) == 1


def test_nap_theo_cau_hinh_chon_lop_artists(tmp_path):
    duong_dan = tmp_path / "artists.csv"
    duong_dan.write_text("id,genres\nid_1,pop\n", encoding="utf-8")

    bang = nap_theo_cau_hinh(duong_dan, CAU_HINH_MAU)
    assert len(bang) == 1


def test_nap_theo_cau_hinh_ten_tep_khong_khop(tmp_path):
    duong_dan = tmp_path / "nguon_khac.csv"
    duong_dan.write_text("cot_la_1,cot_la_2\n1,2\n", encoding="utf-8")

    with pytest.raises(LoiCauHinhError):
        nap_theo_cau_hinh(duong_dan, CAU_HINH_MAU)


# ---------- nap_du_lieu ----------


def test_nap_du_lieu_binh_thuong(tmp_path):
    duong_dan = tmp_path / "tracks.csv"
    duong_dan.write_text(
        "id,name,popularity,duration_ms,id_artists,release_date\n"
        "id_1,Bai_hat_1,60,210000,['id_Nghe_si_1'],1975\n",
        encoding="utf-8",
    )

    bang = nap_du_lieu(duong_dan)
    assert len(bang) == 1


def test_nap_du_lieu_thu_muc_hop_nhat_hai_nguon(tmp_path):
    (tmp_path / "tracks.csv").write_text(
        "id,name,popularity,duration_ms,id_artists,release_date\n"
        "t1,Bai 1,60,210000,['a1'],1975\n",
        encoding="utf-8",
    )
    (tmp_path / "artists.csv").write_text(
        "id,followers,genres,name,popularity\n"
        "a1,1000,['pop'],Nghe si 1,55\n",
        encoding="utf-8",
    )

    bang = nap_du_lieu(tmp_path)
    assert len(bang) == 1
    assert bang["the_loai_chinh"].tolist() == ["Pop"]


def test_nap_du_lieu_nhan_dien_theo_cot_tracks(tmp_path):
    duong_dan = tmp_path / "du_lieu_bai_hat_moi.csv"
    duong_dan.write_text(
        "id,name,popularity,duration_ms,id_artists,release_date\n"
        "id_1,Bai_hat_1,60,210000,['id_Nghe_si_1'],1975\n",
        encoding="utf-8",
    )

    bang = nap_du_lieu(duong_dan)
    assert len(bang) == 1


def test_nap_du_lieu_nhan_dien_theo_cot_artists(tmp_path):
    duong_dan = tmp_path / "du_lieu_nghe_si_moi.csv"
    duong_dan.write_text(
        "id,followers,genres,name,popularity\n"
        "art_1,1000,['pop'],Nghe_si_1,55\n",
        encoding="utf-8",
    )

    bang = nap_du_lieu(duong_dan)
    assert len(bang) == 1


def test_nap_du_lieu_thieu_cot_bat_buoc(tmp_path):
    duong_dan = tmp_path / "tracks.csv"
    duong_dan.write_text("id\nid_1\n", encoding="utf-8")

    with pytest.raises(ThieuCotError):
        nap_du_lieu(duong_dan)


def test_nap_du_lieu_tep_khong_ton_tai(tmp_path):
    duong_dan = tmp_path / "tracks.csv"

    with pytest.raises(LoiDuLieuSpotify):
        nap_du_lieu(duong_dan)


def test_nap_du_lieu_ten_tep_khong_khop(tmp_path):
    duong_dan = tmp_path / "nguon_khac.csv"
    duong_dan.write_text("cot_la_1,cot_la_2\n1,2\n", encoding="utf-8")

    with pytest.raises(LoiCauHinhError):
        nap_du_lieu(duong_dan)


# ---------- doc_cau_hinh ----------


def test_doc_cau_hinh_binh_thuong():
    cau_hinh = doc_cau_hinh(GOC / "cau_hinh.yaml")
    assert "duong_dan" in cau_hinh


def test_doc_cau_hinh_tep_khong_ton_tai(tmp_path):
    with pytest.raises(LoiCauHinhError):
        doc_cau_hinh(tmp_path / "khong_co.yaml")


def test_doc_cau_hinh_thieu_khoa(tmp_path):
    duong_dan = tmp_path / "cau_hinh.yaml"
    duong_dan.write_text("du_an:\n  seed: 42\n", encoding="utf-8")

    with pytest.raises(LoiCauHinhError):
        doc_cau_hinh(duong_dan)


def test_doc_cau_hinh_tep_rong(tmp_path):
    duong_dan = tmp_path / "cau_hinh.yaml"
    duong_dan.write_text("", encoding="utf-8")

    with pytest.raises(LoiCauHinhError):
        doc_cau_hinh(duong_dan)


def test_nap_du_lieu_bang_rong(tmp_path):
    """Ca bien tren ham cong khai: bang tracks rong phai nem LoiDuLieuSpotify."""
    duong_dan = tmp_path / "tracks.csv"
    duong_dan.write_text(
        "id,name,popularity,duration_ms,id_artists,release_date\n",
        encoding="utf-8",
    )
    with pytest.raises(LoiDuLieuSpotify):
        nap_du_lieu(duong_dan)


def test_nap_du_lieu_cot_toan_gia_tri_thieu(tmp_path):
    """Ca bien tren ham cong khai: cot bat buoc toan NaN phai nem LoiDuLieuSpotify."""
    duong_dan = tmp_path / "tracks.csv"
    duong_dan.write_text(
        "id,name,popularity,duration_ms,id_artists,release_date\n"
        "t1,Bai 1,,210000,['a1'],1980\n"
        "t2,Bai 2,,180000,['a2'],1990\n",
        encoding="utf-8",
    )
    with pytest.raises(LoiDuLieuSpotify):
        nap_du_lieu(duong_dan)


def test_nap_artists_loai_dong_id_thieu_nan(tmp_path):
    """Dam bao dong co id la NaN trong artists.csv thuc su bi loai bo."""
    duong_dan = tmp_path / "artists.csv"
    duong_dan.write_text(
        "id,genres\na1,['pop']\n,['rock']\n  ,['jazz']\n",
        encoding="utf-8",
    )
    bang = NapArtistsCsv(duong_dan, ["id", "genres"]).doc_du_lieu()
    assert bang["id"].tolist() == ["a1"]