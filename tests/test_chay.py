"""Kiem thu don vi cho mo-dun giao dien dong lenh chay.py."""

import json
from pathlib import Path

import pandas as pd
import pytest
import yaml

from spotify_the_loai.chay import chay_quy_trinh, lay_duong_dan_cau_hinh


def test_lay_duong_dan_cau_hinh_mac_dinh() -> None:
    """Kiem tra lay duong dan mac dinh khi khong truyen tham so dong lenh."""
    assert lay_duong_dan_cau_hinh(["chay.py"]) == Path("cau_hinh.yaml")
    assert lay_duong_dan_cau_hinh(["chay.py", "rieng.yaml"]) == Path("rieng.yaml")


def test_chay_quy_trinh_thieu_cau_hinh(tmp_path: Path) -> None:
    """Kiem tra nem FileNotFoundError khi tep cau hinh khong ton tai."""
    with pytest.raises(FileNotFoundError):
        chay_quy_trinh(tmp_path / "khong_ton_tai.yaml")


def test_chay_quy_trinh_xuat_tom_tat_json(tmp_path: Path) -> None:
    """Kiem tra chay tron ven quy trinh tren du lieu mau va xuat tom_tat.json."""
    tracks_path = tmp_path / "tracks.csv"
    artists_path = tmp_path / "artists.csv"

    pd.DataFrame(
        {
            "id": ["t1", "t2", "t3", "t4"],
            "name": ["Bai 1", "Bai 2", "Bai 3", "Bai 4"],
            "release_date": ["1975-05-01", "2018-08-12", "1972-01-10", "2019-11-20"],
            "id_artists": ["['a1']", "['a1']", "['a2']", "['a2']"],
            "popularity": [70, 80, 40, 50],
            "duration_ms": [240000, 180000, 300000, 210000],
        }
    ).to_csv(tracks_path, index=False)

    pd.DataFrame(
        {
            "id": ["a1", "a2"],
            "name": ["Nghe si Pop", "Nghe si Rock"],
            "followers": [1000, 500],
            "popularity": [75, 45],
            "genres": ["['pop']", "['rock']"],
        }
    ).to_csv(artists_path, index=False)

    tep_json = tmp_path / "ket_qua" / "tom_tat.json"
    cau_hinh = {
        "duong_dan": {
            "tracks_tho": str(tracks_path),
            "artists_tho": str(artists_path),
            "du_lieu_trung_gian": str(tmp_path / "interim.csv"),
            "du_lieu_sach": str(tmp_path / "sach.csv"),
            "thu_muc_bang": str(tmp_path / "bang"),
            "tom_tat_json": str(tep_json),
        },
        "loc_thoi_gian": {
            "nam_bat_dau": 1970,
            "nam_ket_thuc": 2020,
            "moc_qua_khu": [1970, 1979],
            "moc_hien_tai": [2010, 2020],
        },
        "quy_tac_hop_nhat": {
            "cach_lay_nghe_si": "nghe_si_dau_tien",
            "nhan_mac_dinh_thieu_the_loai": "Khac",
        },
        "nhom_the_loai": {
            "Pop": ["pop"],
            "Rock": ["rock"],
        },
    }

    tep_cau_hinh = tmp_path / "cau_hinh.yaml"
    with open(tep_cau_hinh, "w", encoding="utf-8") as tep:
        yaml.safe_dump(cau_hinh, tep, allow_unicode=True)

    chay_quy_trinh(tep_cau_hinh)

    assert tep_json.exists()
    with open(tep_json, "r", encoding="utf-8") as tep:
        du_lieu_json = json.load(tep)

    assert du_lieu_json["nhom_pho_bien_nhat"] == "Pop"
    assert du_lieu_json["nhom_it_pho_bien_nhat"] == "Rock"
    assert du_lieu_json["chenh_lech_do_pho_bien"] == pytest.approx(30.0)