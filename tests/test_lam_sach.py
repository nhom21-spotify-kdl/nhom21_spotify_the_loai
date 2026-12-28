"""Kiem thu mo-dun lam_sach."""

import sys
from pathlib import Path

import pandas as pd
import pytest
import yaml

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
    "nhom_the_loai": {
        "Pop": ["pop"],
        "Rock": ["rock"],
        "Hip-Hop/Rap": ["hip hop"],
        "Jazz/Blues": ["jazz"],
    },
    "quy_tac_hop_nhat": {
        "cach_lay_nghe_si": "nghe_si_dau_tien",
        "loai_tru_khi_xep_hang": ["Khac"],
        "nhan_mac_dinh_thieu_the_loai": "Khac",
    },
    "bieu_do": {"dpi": 150},
}


def _ghi_cau_hinh_tam(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Ghi cau_hinh.yaml vao thu muc tam va chuyen thu muc lam viec sang do."""
    tep = tmp_path / "cau_hinh.yaml"
    with open(tep, "w", encoding="utf-8") as f:
        yaml.safe_dump(CAU_HINH, f, allow_unicode=True)
    monkeypatch.chdir(tmp_path)


@pytest.fixture
def bo() -> BoLamSachSpotify:
    """Tao bo lam sach moi cho moi ca kiem thu."""
    return BoLamSachSpotify(CAU_HINH)


def test_lam_sach_ca_thuong(bo: BoLamSachSpotify) -> None:
    """Truong hop thuong: trich dung nam o ca ba dinh dang ngay va ep kieu so."""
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


def test_lam_sach_bang_rong(bo: BoLamSachSpotify) -> None:
    """Ca bien bat buoc: bang rong phai phat LoiDuLieuSpotify."""
    rong = pd.DataFrame(columns=["id", "release_date", "popularity", "duration_ms"])
    with pytest.raises(LoiDuLieuSpotify):
        bo.lam_sach(rong)


def test_lam_sach_thieu_cot_bat_buoc(bo: BoLamSachSpotify) -> None:
    """Ca bien bat buoc: thieu cot loi phai phat ThieuCotError."""
    with pytest.raises(ThieuCotError):
        bo.lam_sach(pd.DataFrame({"id": ["a"], "release_date": ["2000"]}))


def test_lam_sach_cot_toan_gia_tri_thieu(bo: BoLamSachSpotify) -> None:
    """Ca bien bat buoc: cot loi toan NaN phai phat LoiDuLieuSpotify."""
    df = pd.DataFrame({
        "id": ["a", "b"],
        "release_date": ["2000", "2001"],
        "popularity": [None, None],
        "duration_ms": [1000, 2000],
    })
    with pytest.raises(LoiDuLieuSpotify):
        bo.lam_sach(df)


def test_lam_sach_khong_sua_df_goc_va_goi_hai_lan_giong_nhau(bo: BoLamSachSpotify) -> None:
    """Bat bien: khong sua df dau vao, goi hai lan ra cung ket qua."""
    df = pd.read_csv(MAU / "lam_sach_mau.csv")
    goc = df.copy()
    kq1 = bo.lam_sach(df)
    kq2 = bo.lam_sach(df)
    pd.testing.assert_frame_equal(df, goc)
    pd.testing.assert_frame_equal(kq1, kq2)
    pd.testing.assert_frame_equal(bo.lam_sach(kq1), kq1)


def test_thong_ke_lam_sach_bat_bien_khop_dap_so_tinh_tay(bo: BoLamSachSpotify) -> None:
    """Kiem thu bat bien: so sanh voi dap so tinh tay tren tep mau lam_sach_mau.csv.

    Tep co 12 dong (t01..t11, t11 lap lai). Tinh tay:
    - gia_tri_thieu = 2: release_date trong o t08, popularity trong o t09.
    - ban_ghi_trung = 1: dong t11 thu hai trung ma id.
    - kieu_sai = 4: popularity 'xyz' (t05); release_date '1978' (t02) va '2015-03'
      (t03) chua day du YYYY-MM-DD; release_date 'abc' (t04) khong doc duoc.
    - danh_muc_chuan_hoa = 2: 'pop' -> 'Pop' (t03), 'Latin' -> 'Khac' (t10).
    Sau lam sach con 5 dong: t01, t02, t03, t10, t11.
    """
    truoc = pd.read_csv(MAU / "lam_sach_mau.csv")
    sau = bo.lam_sach(truoc)
    assert sau["id"].tolist() == ["t01", "t02", "t03", "t10", "t11"]
    assert bo.thong_ke_lam_sach(truoc, sau) == {
        "gia_tri_thieu": 2,
        "ban_ghi_trung": 1,
        "kieu_sai": 4,
        "danh_muc_chuan_hoa": 2,
    }


def test_thong_ke_lam_sach_bang_tinh_tay_co_genres(bo: BoLamSachSpotify) -> None:
    """Dem tay tren bang 5 dong co cot name va genres.

    - gia_tri_thieu: 1 (popularity None) + 1 (name None) + 1 (genres '[]') = 3
    - ban_ghi_trung: 1 (id 'b' lap lai)
    - kieu_sai: 1 (popularity 'loi') + 3 (release_date '2005', '2005', '2010-03') = 4
    - danh_muc_chuan_hoa: 4 ('pop'->'Pop', 'latin'->'Khac' x2, None->'Khac')
    """
    truoc = pd.DataFrame({
        "id": ["a", "b", "b", "c", "d"],
        "name": ["Bai 1", "Bai 2", "Bai 2", None, "Bai 4"],
        "release_date": ["1999-05-01", "2005", "2005", "2010-03", "2015-01-01"],
        "popularity": ["50", "60", "60", "loi", None],
        "duration_ms": [180000, 200000, 200000, 150000, 210000],
        "genres": ["['pop']", "['latin']", "['latin']", "[]", "['rock']"],
        "the_loai_chinh": ["pop", "latin", "latin", "Rock", None],
    })
    sau = bo.lam_sach(truoc)
    assert sau["id"].tolist() == ["a", "b"]
    assert bo.thong_ke_lam_sach(truoc, sau) == {
        "gia_tri_thieu": 3,
        "ban_ghi_trung": 1,
        "kieu_sai": 4,
        "danh_muc_chuan_hoa": 4,
    }


def test_thong_ke_lam_sach_sau_khong_khop_truoc(bo: BoLamSachSpotify) -> None:
    """Ca bien: bang 'sau' khong phai ket qua lam sach cua 'truoc' thi bao loi."""
    truoc = pd.read_csv(MAU / "lam_sach_mau.csv")
    with pytest.raises(LoiDuLieuSpotify):
        bo.thong_ke_lam_sach(truoc, truoc.iloc[:2])


def test_thong_ke_lam_sach_thieu_id_va_ngay_hong(bo: BoLamSachSpotify) -> None:
    """Ca bien: thieu cot id phai loi; ngay hong chi dem mot lan."""
    with pytest.raises(ThieuCotError):
        bo.thong_ke_lam_sach(
            pd.DataFrame({"release_date": ["2020-01-01"]}), pd.DataFrame()
        )

    df = pd.DataFrame({
        "id": ["a", "b"],
        "release_date": ["abcd", "2020-01-01"],
        "popularity": [50, 60],
        "duration_ms": [180000, 200000],
    })
    tk = bo.thong_ke_lam_sach(df, df.iloc[1:])
    assert tk["kieu_sai"] == 1


def test_thong_ke_lam_sach_dung_4_khoa(bo: BoLamSachSpotify) -> None:
    """Ket qua co dung 4 khoa, moi gia tri la so nguyen."""
    df = pd.read_csv(MAU / "lam_sach_mau.csv")
    thong_ke = bo.thong_ke_lam_sach(df, bo.lam_sach(df))
    assert set(thong_ke) == {
        "gia_tri_thieu", "ban_ghi_trung", "kieu_sai", "danh_muc_chuan_hoa"}
    assert all(isinstance(v, int) for v in thong_ke.values())


def test_trich_nam_ba_dinh_dang_ra_cung_mot_nam() -> None:
    """Ba dinh dang ngay cho cung mot nam; chuoi hong tra ve None."""
    trich = BoLamSachSpotify.trich_nam
    assert trich("1999") == 1999
    assert trich("1999-05") == 1999
    assert trich("1999-05-01") == 1999
    assert trich("abc") is None
    assert trich("") is None
    assert trich(None) is None


def test_lam_sach_cau_hinh_khong_hop_le_bao_loi() -> None:
    """Ca bien: cau hinh rong hoac khong phai dict phai phat LoiCauHinhError."""
    with pytest.raises(LoiCauHinhError):
        BoLamSachSpotify({})
    with pytest.raises(LoiCauHinhError):
        BoLamSachSpotify("khong phai dict")


def test_lam_sach_doi_cau_hinh_thi_ket_qua_doi_theo() -> None:
    """Doi quy tac nhom trong cau hinh thi nhan chuan hoa doi theo."""
    df = pd.read_csv(MAU / "lam_sach_mau.csv")
    cau_hinh_moi = {
        "nhom_the_loai": {**CAU_HINH["nhom_the_loai"], "Latin": ["latin"]},
        "quy_tac_hop_nhat": CAU_HINH["quy_tac_hop_nhat"],
    }
    kq_cu = BoLamSachSpotify(CAU_HINH).lam_sach(df)
    kq_moi = BoLamSachSpotify(cau_hinh_moi).lam_sach(df)
    assert kq_cu.loc[kq_cu["id"] == "t10", "the_loai_chinh"].iloc[0] == "Khac"
    assert kq_moi.loc[kq_moi["id"] == "t10", "the_loai_chinh"].iloc[0] == "Latin"
    trung = pd.DataFrame({
        "id": ["a", "b"], "name": ["X", "X"],
        "release_date": ["2000", "2001"],
        "popularity": [10, 20], "duration_ms": [1000, 1000],
    })
    cau_hinh_trung = {**CAU_HINH, "khoa_trung_noi_dung": ["name", "duration_ms"]}
    assert BoLamSachSpotify(cau_hinh_trung).lam_sach(trung)["id"].tolist() == ["a"]


def test_lam_sach_ham_vo_mong_giong_lop(
    bo: BoLamSachSpotify, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ham cong khai cho ket qua giong het phuong thuc cua lop."""
    _ghi_cau_hinh_tam(tmp_path, monkeypatch)
    df = pd.read_csv(MAU / "lam_sach_mau.csv")
    kq = lam_sach(df)
    pd.testing.assert_frame_equal(kq, bo.lam_sach(df))
    assert thong_ke_lam_sach(df, kq) == bo.thong_ke_lam_sach(df, kq)


def test_lam_sach_mot_tham_so_chuan_hoa_nhan(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ham cong khai chuan hoa nhan the loai ve dung ten trong cau hinh."""
    _ghi_cau_hinh_tam(tmp_path, monkeypatch)
    df = pd.read_csv(MAU / "lam_sach_mau.csv")
    kq = lam_sach(df)
    assert kq["id"].tolist() == ["t01", "t02", "t03", "t10", "t11"]
    assert kq["the_loai_chinh"].tolist() == [
        "Pop", "Rock", "Pop", "Khac", "Hip-Hop/Rap"]


def test_lam_sach_loai_popularity_ngoai_mien(bo: BoLamSachSpotify) -> None:
    """Ca bien: popularity < 0 hoac > 100 phai bi loai bo."""
    df = pd.DataFrame({
        "id": ["a", "b", "c"],
        "release_date": ["1990", "2000", "2010"],
        "popularity": [-5, 50, 120],
        "duration_ms": [180000, 200000, 190000],
    })
    kq = bo.lam_sach(df)
    assert kq["id"].tolist() == ["b"]


def test_lam_sach_loai_ngay_khong_ton_tai_nhu_31_thang_2(bo: BoLamSachSpotify) -> None:
    """Ca bien: ngay khong co that nhu 2020-02-31 phai bi coi la sai dinh dang."""
    assert BoLamSachSpotify.trich_nam("2020-02-31") is None
    df = pd.DataFrame({
        "id": ["a", "b"],
        "release_date": ["2020-02-31", "2020-02-29"],
        "popularity": [50, 60],
        "duration_ms": [180000, 200000],
    })
    kq = bo.lam_sach(df)
    assert kq["id"].tolist() == ["b"]


def test_thong_ke_lam_sach_sau_nhieu_hon_truoc_bao_loi(bo: BoLamSachSpotify) -> None:
    """Kiem tra tham so sau duoc doi chieu hop le trong thong_ke_lam_sach."""
    truoc = pd.DataFrame({"id": ["a"]})
    sau = pd.DataFrame({"id": ["a", "b"]})
    with pytest.raises(LoiDuLieuSpotify):
        bo.thong_ke_lam_sach(truoc, sau)


def test_lam_sach_ham_cong_khai_bang_rong(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ca bien bat buoc tren ham cong khai lam_sach: bang rong."""
    _ghi_cau_hinh_tam(tmp_path, monkeypatch)
    rong = pd.DataFrame(columns=["id", "release_date", "popularity", "duration_ms"])
    with pytest.raises(LoiDuLieuSpotify):
        lam_sach(rong)


def test_lam_sach_ham_cong_khai_thieu_cot_bat_buoc(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ca bien bat buoc tren ham cong khai lam_sach: thieu cot loi."""
    _ghi_cau_hinh_tam(tmp_path, monkeypatch)
    with pytest.raises(ThieuCotError):
        lam_sach(pd.DataFrame({"id": ["a"], "release_date": ["2000"]}))


def test_lam_sach_ham_cong_khai_cot_toan_gia_tri_thieu(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ca bien bat buoc tren ham cong khai lam_sach: cot loi toan NaN."""
    _ghi_cau_hinh_tam(tmp_path, monkeypatch)
    df = pd.DataFrame({
        "id": ["a", "b"],
        "release_date": [None, None],
        "popularity": [50, 60],
        "duration_ms": [1000, 2000],
    })
    with pytest.raises(LoiDuLieuSpotify):
        lam_sach(df)


def test_thong_ke_lam_sach_ham_cong_khai_bat_bien(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ham cong khai thong_ke_lam_sach cho dung dap so tinh tay tren tep mau."""
    _ghi_cau_hinh_tam(tmp_path, monkeypatch)
    truoc = pd.read_csv(MAU / "lam_sach_mau.csv")
    assert thong_ke_lam_sach(truoc, lam_sach(truoc)) == {
        "gia_tri_thieu": 2,
        "ban_ghi_trung": 1,
        "kieu_sai": 4,
        "danh_muc_chuan_hoa": 2,
    }


def test_thong_ke_lam_sach_ham_cong_khai_thieu_cot_id(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ca bien tren ham cong khai thong_ke_lam_sach: bang truoc thieu cot id."""
    _ghi_cau_hinh_tam(tmp_path, monkeypatch)
    with pytest.raises(ThieuCotError):
        thong_ke_lam_sach(pd.DataFrame({"name": ["a"]}), pd.DataFrame())


def test_thong_ke_lam_sach_ham_cong_khai_bang_rong(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ca bien tren ham cong khai thong_ke_lam_sach: bang truoc rong."""
    _ghi_cau_hinh_tam(tmp_path, monkeypatch)
    rong = pd.DataFrame(columns=["id", "release_date", "popularity", "duration_ms"])
    with pytest.raises(LoiDuLieuSpotify):
        thong_ke_lam_sach(rong, rong)
