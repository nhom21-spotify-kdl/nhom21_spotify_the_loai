"""Kiem thu giao dien dong lenh chay.py va khuon tep tom_tat.json."""

import json
import shutil
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
for duong_dan in (GOC, GOC / "src"):
    if str(duong_dan) not in sys.path:
        sys.path.insert(0, str(duong_dan))

import pytest
import yaml

import chay

THU_MUC_MAU = Path(__file__).resolve().parent / "du_lieu_mau"
TRACKS_MAU = THU_MUC_MAU / "tracks_mau.csv"
ARTISTS_MAU = THU_MUC_MAU / "artists_mau.csv"


def _tao_cau_hinh_day_du(tmp_path: Path) -> Path:
    """Tao tep cau_hinh.yaml day du cac khoa bat buoc cua doc_cau_hinh va chay.py."""
    cau_hinh = {
        "du_an": {
            "nhom": "21",
            "thanh_vien": ["25280029", "25280080", "25280089", "25280092"],
            "cau_hoi": "Do pho bien trung vi va thoi luong bai hat thay doi the nao?",
            "seed": 2026,
        },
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
        "cot_bat_buoc": {
            "tracks": ["id", "name", "release_date", "id_artists", "popularity", "duration_ms"],
            "artists": ["id", "name", "genres"],
        },
        "quy_tac_hop_nhat": {
            "cach_lay_nghe_si": "nghe_si_dau_tien",
            "nhan_mac_dinh_thieu_the_loai": "Khac",
            "loai_tru_khi_xep_hang": ["Khac"],
        },
        "bieu_do": {"dpi": 150},
        "nhom_the_loai": {
            "Pop": ["pop"],
            "Rock": ["rock", "metal", "punk", "grunge"],
            "Hip-Hop/Rap": ["hip hop", "rap", "trap"],
            "Electronic/Dance": ["edm", "electronic", "house", "techno", "trance", "dance"],
            "Jazz/Blues": ["jazz", "blues", "soul", "funk"],
            "Classical/Soundtrack": ["classical", "soundtrack", "orchestra", "opera"],
        },
    }
    tep_ch = tmp_path / "cau_hinh.yaml"
    with open(tep_ch, "w", encoding="utf-8") as tep:
        yaml.safe_dump(cau_hinh, tep, allow_unicode=True)
    return tep_ch


def test_main_giai_doan_khong_hop_le() -> None:
    """Kiem tra argparse thoat voi ma khac 0 khi truyen sai gia tri --giai-doan."""
    with pytest.raises(SystemExit) as loi:
        chay.main(["--giai-doan", "khong-hop-le"])
    assert loi.value.code != 0


def test_main_thieu_tep_cau_hinh(tmp_path: Path) -> None:
    """Kiem tra tra ve ma 1 va in [loi] gon gang khi thieu tep cau hinh."""
    ma_thoat = chay.main(
        ["--giai-doan", "phan-tich", "--cau-hinh", str(tmp_path / "khong_co.yaml")]
    )
    assert ma_thoat == 1


def test_main_thieu_khoa_du_an_trong_cau_hinh(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Kiem tra bao loi khi cau_hinh.yaml thieu khoa nhom/thanh_vien/cau_hoi."""
    monkeypatch.setattr(chay, "GOC", tmp_path)
    tep_ch = _tao_cau_hinh_day_du(tmp_path)
    with open(tep_ch, encoding="utf-8") as tep:
        du_lieu = yaml.safe_load(tep)
    del du_lieu["du_an"]["nhom"]
    with open(tep_ch, "w", encoding="utf-8") as tep:
        yaml.safe_dump(du_lieu, tep, allow_unicode=True)

    ma_thoat = chay.main(["--giai-doan", "phan-tich", "--cau-hinh", str(tep_ch)])
    assert ma_thoat == 1
    assert "nhom" in capsys.readouterr().err


def test_main_giai_doan_tat_ca_tich_hop_that(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Kiem tra luong tat-ca chay that qua 4 giai doan tren tracks_mau va artists_mau."""
    monkeypatch.setattr(chay, "GOC", tmp_path)
    tep_ch = _tao_cau_hinh_day_du(tmp_path)

    thu_muc_raw = tmp_path / "data" / "raw"
    thu_muc_raw.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(TRACKS_MAU, thu_muc_raw / "tracks.csv")
    shutil.copyfile(ARTISTS_MAU, thu_muc_raw / "artists.csv")

    ma_thoat = chay.main(["--giai-doan", "tat-ca", "--cau-hinh", str(tep_ch)])
    assert ma_thoat == 0
    dau_ra = capsys.readouterr().out
    for buoc in ("nap", "lam-sach", "phan-tich", "bieu-do"):
        assert f"[xong] {buoc}" in dau_ra

    tep_json = tmp_path / "ket_qua" / "tom_tat.json"
    tep_log = tmp_path / "ket_qua" / "nhat_ky.log"
    assert tep_json.exists()
    assert tep_log.exists()

    with open(tep_json, encoding="utf-8") as tep:
        tom_tat = json.load(tep)
    assert list(tom_tat.keys()) == chay.CAC_KHOA_TOM_TAT
    assert tom_tat["nhom"] == "21"
    assert len(tom_tat["thanh_vien"]) == 4
    assert tom_tat["seed"] == 2026
    assert len(tom_tat["bang"]) == 3
    assert len(tom_tat["hinh"]) == 3
    for duong_hinh in tom_tat["hinh"]:
        assert (tmp_path / duong_hinh).is_file()

    noi_dung_log = tep_log.read_text(encoding="utf-8")
    assert "vao=" in noi_dung_log and "ra=" in noi_dung_log