"""Kiem tra thu cac lop va ham nap du lieu"""

import pytest

from src.spotify_the_loai.lop_co_so import (BoNapNguon, LoiDuLieuSpotify, ThieuCotError)
from src.spotify_the_loai.nap import NapArtistsCsv, NapTracksCsv


def test_nap_tracks_binh_thuong(tmp_path):
    duong_dan = tmp_path / "tracks.csv"
    # Tep co id va name, co 2 bai hat -> bang in ra phai co 2 dong
    duong_dan.write_text("id,name\nid_1,Bai_hat_1\nid_2,Bai_hat_2\n", encoding="utf-8") 

    bang = NapTracksCsv(duong_dan, ["id", "name"]).doc_du_lieu()

    if len(bang) != 2:
        raise AssertionError("Bang phai co 2 dong")


def test_nap_tracks_thieu_cot_bat_buoc(tmp_path):
    duong_dan = tmp_path / "tracks.csv"
    # Tep co id va name
    duong_dan.write_text("id,name\nid_1,Bai_hat_1\nid_2,Bai_hat_2\n", encoding="utf-8") 
    
    # Yeu cau them cot popularity -> ThieuCotError
    with pytest.raises(ThieuCotError):
        NapTracksCsv(duong_dan, ["id", "popularity"]).doc_du_lieu()


def test_nap_tracks_tep_khong_ton_tai(tmp_path):
    duong_dan = tmp_path / "tracks.csv"

    # Tep khong duoc tao nen khong ton tai
    with pytest.raises(LoiDuLieuSpotify):
        NapTracksCsv(duong_dan, ["id"]).doc_du_lieu()


def test_nap_tracks_chi_co_tieu_de(tmp_path):
    duong_dan = tmp_path / "tracks.csv"
    # Tep chi co dong tieu de id va name, khong co bai hat nao -> bang co 0 dong
    duong_dan.write_text("id,name\n", encoding="utf-8")

    bang = NapTracksCsv(duong_dan, ["id", "name"]).doc_du_lieu()

    if len(bang) != 0:
        raise AssertionError("Bang phai co 0 dong")


def test_nap_artists_binh_thuong(tmp_path):
    duong_dan = tmp_path / "artists.csv"
    # Tep co id va genres, co 2 nghe si -> bang in ra phai co 2 dong
    duong_dan.write_text("id,genres\nid_1,pop\nid_2,rock\n", encoding="utf-8") 
    
    bang = NapArtistsCsv(duong_dan, ["id", "genres"]).doc_du_lieu()

    if len(bang) != 2:
        raise AssertionError("Bang phai co 2 dong")


def test_nap_artists_thieu_cot_bat_buoc(tmp_path):
    duong_dan = tmp_path / "artists.csv"
    # Tep co id va name
    duong_dan.write_text("id,name\nid_1,Nghe_si_1\nid_2,Nghe_si_2\n", encoding="utf-8")
    
    # Yeu cau them cot genres -> ThieuCotError
    with pytest.raises(ThieuCotError):
        NapArtistsCsv(duong_dan, ["id", "genres"]).doc_du_lieu()


def test_nap_artists_tep_khong_ton_tai(tmp_path):
    duong_dan = tmp_path / "artists.csv"

    # Tep khong duoc tao nen khong ton tai
    with pytest.raises(LoiDuLieuSpotify):
        NapArtistsCsv(duong_dan, ["id"]).doc_du_lieu()


def test_nap_artists_chi_co_tieu_de(tmp_path):
    duong_dan = tmp_path / "artists.csv"
    # Tep chi co dong tieu de la id va genres, khong co nghe si nao -> bang co 0 dong
    duong_dan.write_text("id,genres\n", encoding="utf-8")

    bang = NapArtistsCsv(duong_dan, ["id", "genres"]).doc_du_lieu()

    if len(bang) != 0:
        raise AssertionError("Bang phai co 0 dong")


def test_bo_nap_nguon_khong_tao_truc_tiep():
    # BoNapNguon la lop truu tuong nen tao truc tiep phai bao TypeError
    with pytest.raises(TypeError):
        BoNapNguon("tracks.csv", ["id"])