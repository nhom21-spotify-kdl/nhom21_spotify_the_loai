"""Kiem thu tich hop cho chay.py (CLI va luong xu ly 4 giai doan)."""

import json
import shutil
import sys
from pathlib import Path

import pytest
import yaml

GOC_DU_AN = Path(__file__).resolve().parent.parent
if str(GOC_DU_AN) not in sys.path:
    sys.path.insert(0, str(GOC_DU_AN))
if str(GOC_DU_AN / "src") not in sys.path:
    sys.path.insert(0, str(GOC_DU_AN / "src"))

import chay  # noqa: E402

THU_MUC_MAU = GOC_DU_AN / "tests" / "du_lieu_mau"
TRACKS_MAU = THU_MUC_MAU / "tracks_mau.csv"
ARTISTS_MAU = THU_MUC_MAU / "artists_mau.csv"


def _tao_cau_hinh_day_du(thu_muc_goc: Path) -> Path:
    """Tao tep cau_hinh.yaml day du trong thu muc tam cho kiem thu tich hop."""
    cau_hinh = {
        "du_an": {
            "ten": "Phan tich the loai nhac Spotify",
            "nhom": "Nhom 21",
            "thanh_vien": ["25280029", "25280080", "25280089", "25280092"],
            "cau_hoi": "The loai nao pho bien nhat va thoi luong thay doi ra sao?",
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
            "tracks": [
                "id",
                "popularity",
                "duration_ms",
                "id_artists",
                "release_date",
            ],
            "artists": ["id", "genres"],
        },
        "quy_tac_hop_nhat": {
            "cach_lay_nghe_si": "nghe_si_dau_tien",
            "nhan_mac_dinh_thieu_the_loai": "Khac",
            "loai_tru_khi_xep_hang": ["Khac", "Hip-Hop/Rap", "Jazz/Blues", "Rock"],
        },
        "nhom_the_loai": {
            "Pop": ["pop"],
            "Rock": ["rock"],
            "Hip-Hop/Rap": ["hip hop", "rap"],
            "Jazz/Blues": ["jazz", "blues"],
        },
        "ngoai_le_the_loai": ["grand rapids", "rapa nui", "therapy", "vibraphone"],
        "khoa_trung_noi_dung": ["name", "ten_nghe_si", "nam_phat_hanh"],
        "phan_tich": {"so_bai_toi_thieu": 1},
        "bieu_do": {"dpi": 150},
    }
    tep_ch = thu_muc_goc / "cau_hinh.yaml"
    with open(tep_ch, "w", encoding="utf-8") as f:
        yaml.safe_dump(cau_hinh, f, allow_unicode=True)
    return tep_ch


def test_main_giai_doan_tat_ca_tich_hop_that(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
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

    ket_qua_in = capsys.readouterr().out
    for buoc in ("nap", "lam-sach", "phan-tich", "bieu-do"):
        assert f"[xong] {buoc}" in ket_qua_in

    tep_tom_tat = tmp_path / "ket_qua" / "tom_tat.json"
    assert tep_tom_tat.exists()
    with open(tep_tom_tat, encoding="utf-8") as f:
        tom_tat = json.load(f)

    assert list(tom_tat.keys()) == chay.CAC_KHOA_TOM_TAT
    assert tom_tat["seed"] == 2026
    assert tom_tat["so_dong_sach"] > 0
    assert len(tom_tat["bang"]) == 3
    assert len(tom_tat["hinh"]) == 4
    assert all((tmp_path / p).is_file() for p in tom_tat["bang"])
    assert all((tmp_path / p).is_file() for p in tom_tat["hinh"])
    nhat_ky = (tmp_path / "ket_qua" / "nhat_ky.log").read_text(encoding="utf-8")
    assert "Nap tracks: vao=11, ra=11, loai=0" in nhat_ky
    assert tom_tat["so_dong_tho"] == 11


def test_main_thieu_tep_cau_hinh_tra_ma_loi(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Kiem tra chay.main tra ma thoat khac 0 khi tep cau hinh khong ton tai."""
    monkeypatch.setattr(chay, "GOC", tmp_path)
    ma_thoat = chay.main(["--giai-doan", "nap", "--cau-hinh", "khong_ton_tai.yaml"])
    assert ma_thoat != 0


def test_main_phan_tich_khi_chua_lam_sach_tra_ma_loi(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Kiem tra chay phan-tich khi chua co tep sach.csv bao loi sach se."""
    monkeypatch.setattr(chay, "GOC", tmp_path)
    tep_ch = _tao_cau_hinh_day_du(tmp_path)
    ma_thoat = chay.main(["--giai-doan", "phan-tich", "--cau-hinh", str(tep_ch)])
    assert ma_thoat != 0


def test_main_du_lieu_mau_voi_cau_hinh_goc_chay_het(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Cau_hinh.yaml goc chay tren du lieu mau (du lieu khac du lieu nhom) van thoat 0."""
    monkeypatch.setattr(chay, "GOC", tmp_path)
    shutil.copyfile(GOC_DU_AN / "cau_hinh.yaml", tmp_path / "cau_hinh.yaml")
    thu_muc_raw = tmp_path / "data" / "raw"
    thu_muc_raw.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(TRACKS_MAU, thu_muc_raw / "tracks.csv")
    shutil.copyfile(ARTISTS_MAU, thu_muc_raw / "artists.csv")

    assert chay.main(["--giai-doan", "tat-ca"]) == 0
    assert "[xong] bieu-do" in capsys.readouterr().out
    assert (tmp_path / "ket_qua" / "tom_tat.json").is_file()


def test_main_loi_cau_hinh_in_ro_khoa(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Cau hinh sai kieu thi thoat ma khac 0 va thong bao neu ro khoa, khong in truy vet."""
    monkeypatch.setattr(chay, "GOC", tmp_path)
    noi_dung = (GOC_DU_AN / "cau_hinh.yaml").read_text(encoding="utf-8")
    (tmp_path / "cau_hinh.yaml").write_text(
        noi_dung.replace("dpi: 150", "dpi: abc"), encoding="utf-8"
    )
    assert chay.main(["--giai-doan", "nap"]) != 0
    loi = capsys.readouterr().err
    assert "bieu_do.dpi" in loi
    assert "Traceback" not in loi


def test_main_giai_doan_khong_hop_le_tra_ma_loi() -> None:
    """Ca bien Muc 5.3: --giai-doan khong nam trong 5 gia tri hop le thoat ma khac 0."""
    with pytest.raises(SystemExit) as loi:
        chay.main(["--giai-doan", "khong-hop-le"])
    assert loi.value.code != 0


def test_main_tai_lap_hai_lan_ra_ket_qua_giong_nhau(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Kiem tra tinh tai lap: chay tat-ca hai lan ra ket_qua giong nhau tung con so."""
    monkeypatch.setattr(chay, "GOC", tmp_path)
    tep_ch = _tao_cau_hinh_day_du(tmp_path)
    thu_muc_raw = tmp_path / "data" / "raw"
    thu_muc_raw.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(TRACKS_MAU, thu_muc_raw / "tracks.csv")
    shutil.copyfile(ARTISTS_MAU, thu_muc_raw / "artists.csv")

    assert chay.main(["--giai-doan", "tat-ca", "--cau-hinh", str(tep_ch)]) == 0
    tt1 = json.loads((tmp_path / "ket_qua" / "tom_tat.json").read_text(encoding="utf-8"))
    assert chay.main(["--giai-doan", "tat-ca", "--cau-hinh", str(tep_ch)]) == 0
    tt2 = json.loads((tmp_path / "ket_qua" / "tom_tat.json").read_text(encoding="utf-8"))

    tt1.pop("thoi_gian_chay_giay")
    tt2.pop("thoi_gian_chay_giay")
    assert tt1 == tt2
