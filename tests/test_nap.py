"""Kiem thu cac lop va ham nap du lieu (NapTracksCsv, NapArtistsCsv, BoNapDuLieu)."""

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
    BoNapDuLieu,
    NapArtistsCsv,
    NapTracksCsv,
    nap_du_lieu,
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
TIEU_DE_TRACKS = "id,name,popularity,duration_ms,id_artists,release_date\n"


# ---------- NapTracksCsv.doc_du_lieu ----------


def test_doc_du_lieu_tracks_binh_thuong(tmp_path: Path) -> None:
    """Truong hop thuong: doc du hai dong cua tracks.csv."""
    duong_dan = tmp_path / "tracks.csv"
    duong_dan.write_text("id,name\nid_1,Bai_hat_1\nid_2,Bai_hat_2\n", encoding="utf-8")

    bo_nap = NapTracksCsv(duong_dan, ["id", "name"])
    bang = bo_nap.doc_du_lieu()
    assert len(bang) == 2
    assert bo_nap.so_dong_doc == 2
    assert bo_nap.so_dong_loai == 0


def test_doc_du_lieu_tracks_thieu_cot_bat_buoc(tmp_path: Path) -> None:
    """Ca bien: thieu cot bat buoc phai phat ThieuCotError."""
    duong_dan = tmp_path / "tracks.csv"
    duong_dan.write_text("id,name\nid_1,Bai_hat_1\nid_2,Bai_hat_2\n", encoding="utf-8")

    with pytest.raises(ThieuCotError):
        NapTracksCsv(duong_dan, ["id", "popularity"]).doc_du_lieu()


def test_doc_du_lieu_tracks_tep_khong_ton_tai(tmp_path: Path) -> None:
    """Ca bien: tep khong ton tai phai phat LoiDuLieuSpotify."""
    with pytest.raises(LoiDuLieuSpotify):
        NapTracksCsv(tmp_path / "tracks.csv", ["id"]).doc_du_lieu()


def test_doc_du_lieu_tracks_bang_rong(tmp_path: Path) -> None:
    """Ca bien: tep chi co dong tieu de phai phat LoiDuLieuSpotify."""
    duong_dan = tmp_path / "tracks.csv"
    duong_dan.write_text("id,name\n", encoding="utf-8")

    with pytest.raises(LoiDuLieuSpotify):
        NapTracksCsv(duong_dan, ["id", "name"]).doc_du_lieu()


def test_doc_du_lieu_tracks_tep_rong_hoan_toan(tmp_path: Path) -> None:
    """Ca bien: tep 0 byte phai phat LoiDuLieuSpotify."""
    duong_dan = tmp_path / "tracks.csv"
    duong_dan.write_text("", encoding="utf-8")

    with pytest.raises(LoiDuLieuSpotify):
        NapTracksCsv(duong_dan, ["id"]).doc_du_lieu()


def test_doc_du_lieu_tracks_cot_toan_gia_tri_thieu(tmp_path: Path) -> None:
    """Ca bien: cot bat buoc toan NaN phai phat LoiDuLieuSpotify."""
    duong_dan = tmp_path / "tracks.csv"
    duong_dan.write_text("id,name\n,Bai_hat_1\n,Bai_hat_2\n", encoding="utf-8")

    with pytest.raises(LoiDuLieuSpotify):
        NapTracksCsv(duong_dan, ["id", "name"]).doc_du_lieu()


def test_doc_du_lieu_tracks_ngay_phat_hanh_dang_chuoi(tmp_path: Path) -> None:
    """release_date phai giu dang chuoi de khong mat dinh dang 'YYYY'."""
    duong_dan = tmp_path / "tracks.csv"
    duong_dan.write_text("id,release_date\nid_1,1975\nid_2,1980-05-01\n", encoding="utf-8")

    bang = NapTracksCsv(duong_dan, ["id", "release_date"]).doc_du_lieu()
    assert bang["release_date"].tolist() == ["1975", "1980-05-01"]


# ---------- NapArtistsCsv.doc_du_lieu ----------


def test_doc_du_lieu_artists_binh_thuong(tmp_path: Path) -> None:
    """Truong hop thuong: doc du hai nghe si."""
    duong_dan = tmp_path / "artists.csv"
    duong_dan.write_text("id,genres\nid_1,pop\nid_2,rock\n", encoding="utf-8")

    bang = NapArtistsCsv(duong_dan, ["id", "genres"]).doc_du_lieu()
    assert len(bang) == 2


def test_doc_du_lieu_artists_thieu_cot_bat_buoc(tmp_path: Path) -> None:
    """Ca bien: artists thieu cot genres phai phat ThieuCotError."""
    duong_dan = tmp_path / "artists.csv"
    duong_dan.write_text("id,name\nid_1,Nghe_si_1\nid_2,Nghe_si_2\n", encoding="utf-8")

    with pytest.raises(ThieuCotError):
        NapArtistsCsv(duong_dan, ["id", "genres"]).doc_du_lieu()


def test_doc_du_lieu_artists_tep_khong_ton_tai(tmp_path: Path) -> None:
    """Ca bien: tep artists khong ton tai phai phat LoiDuLieuSpotify."""
    with pytest.raises(LoiDuLieuSpotify):
        NapArtistsCsv(tmp_path / "artists.csv", ["id"]).doc_du_lieu()


def test_doc_du_lieu_artists_bang_rong(tmp_path: Path) -> None:
    """Ca bien: artists chi co tieu de phai phat LoiDuLieuSpotify."""
    duong_dan = tmp_path / "artists.csv"
    duong_dan.write_text("id,genres\n", encoding="utf-8")

    with pytest.raises(LoiDuLieuSpotify):
        NapArtistsCsv(duong_dan, ["id", "genres"]).doc_du_lieu()


def test_doc_du_lieu_artists_cot_toan_gia_tri_thieu(tmp_path: Path) -> None:
    """Ca bien: cot genres toan NaN phai phat LoiDuLieuSpotify."""
    duong_dan = tmp_path / "artists.csv"
    duong_dan.write_text("id,genres\nid_1,\nid_2,\n", encoding="utf-8")

    with pytest.raises(LoiDuLieuSpotify):
        NapArtistsCsv(duong_dan, ["id", "genres"]).doc_du_lieu()


def test_doc_du_lieu_artists_id_nghe_si_dang_chuoi(tmp_path: Path) -> None:
    """Ma nghe si '001' phai giu dang chuoi, khong bi doi thanh so 1."""
    duong_dan = tmp_path / "artists.csv"
    duong_dan.write_text("id,genres\n001,pop\n", encoding="utf-8")

    bang = NapArtistsCsv(duong_dan, ["id", "genres"]).doc_du_lieu()
    assert bang["id"].tolist() == ["001"]


def test_doc_du_lieu_artists_loai_dong_thieu_id_va_ghi_nhan(tmp_path: Path) -> None:
    """Dong thieu id bi loai, dong thoi bo nap dem dung so dong loai va ly do."""
    duong_dan = tmp_path / "artists.csv"
    duong_dan.write_text(
        "id,genres\na1,['pop']\n,['rock']\n  ,['jazz']\n",
        encoding="utf-8",
    )
    bo_nap = NapArtistsCsv(duong_dan, ["id", "genres"])
    bang = bo_nap.doc_du_lieu()
    assert bang["id"].tolist() == ["a1"]
    assert bo_nap.so_dong_doc == 3
    assert bo_nap.so_dong_loai == 2
    assert "id" in bo_nap.ly_do_loai


def test_doc_du_lieu_lop_truu_tuong_khong_tao_truc_tiep() -> None:
    """Lop truu tuong BoNapNguon khong tao duoc doi tuong truc tiep."""
    with pytest.raises(TypeError):
        BoNapNguon("tracks.csv", ["id"])


# ---------- BoNapDuLieu.nap ----------


def test_nap_chon_lop_tracks_theo_ten_tep(tmp_path: Path) -> None:
    """Ten tep trung cau hinh thi dung NapTracksCsv."""
    duong_dan = tmp_path / "tracks.csv"
    duong_dan.write_text("id,name\nid_1,Bai_hat_1\n", encoding="utf-8")

    bo = BoNapDuLieu(CAU_HINH_MAU)
    assert isinstance(bo.tao_bo_nap(duong_dan), NapTracksCsv)
    assert len(bo.nap(duong_dan)) == 1


def test_nap_chon_lop_artists_theo_ten_tep(tmp_path: Path) -> None:
    """Ten tep artists thi dung NapArtistsCsv."""
    duong_dan = tmp_path / "artists.csv"
    duong_dan.write_text("id,genres\nid_1,pop\n", encoding="utf-8")

    bo = BoNapDuLieu(CAU_HINH_MAU)
    assert isinstance(bo.tao_bo_nap(duong_dan), NapArtistsCsv)
    assert len(bo.nap(duong_dan)) == 1


def test_nap_ten_tep_khong_khop(tmp_path: Path) -> None:
    """Ca bien: tep co luoc do la phai phat LoiCauHinhError."""
    duong_dan = tmp_path / "nguon_khac.csv"
    duong_dan.write_text("cot_la_1,cot_la_2\n1,2\n", encoding="utf-8")

    with pytest.raises(LoiCauHinhError):
        BoNapDuLieu(CAU_HINH_MAU).nap(duong_dan)


def test_nap_cau_hinh_thieu_khoa() -> None:
    """Ca bien: cau hinh thieu muc duong_dan phai phat LoiCauHinhError."""
    with pytest.raises(LoiCauHinhError):
        BoNapDuLieu({"cot_bat_buoc": {}})


# ---------- nap_du_lieu (ham cong khai) ----------


def test_nap_du_lieu_binh_thuong(tmp_path: Path) -> None:
    """Truong hop thuong: chi co tracks.csv thi tra ve bang tracks tho."""
    duong_dan = tmp_path / "tracks.csv"
    duong_dan.write_text(
        TIEU_DE_TRACKS + "id_1,Bai_hat_1,60,210000,['id_Nghe_si_1'],1975\n",
        encoding="utf-8",
    )

    bang = nap_du_lieu(duong_dan)
    assert len(bang) == 1
    assert "the_loai_chinh" not in bang.columns


def _ghi_hai_tep(thu_muc: Path) -> None:
    """Ghi mot cap tracks.csv va artists.csv nho vao thu muc."""
    (thu_muc / "tracks.csv").write_text(
        TIEU_DE_TRACKS + "t1,Bai 1,60,210000,['a1'],1975\n", encoding="utf-8"
    )
    (thu_muc / "artists.csv").write_text(
        "id,followers,genres,name,popularity\na1,1000,['pop'],Nghe si 1,55\n",
        encoding="utf-8",
    )


def test_nap_du_lieu_thu_muc_hop_nhat_hai_nguon(tmp_path: Path) -> None:
    """Truyen thu muc thi hop nhat tracks va artists, co cot the_loai_chinh."""
    _ghi_hai_tep(tmp_path)
    bang = nap_du_lieu(tmp_path)
    assert len(bang) == 1
    assert bang["the_loai_chinh"].tolist() == ["Pop"]


def test_nap_du_lieu_tep_tracks_co_artists_canh_ben(tmp_path: Path) -> None:
    """Truyen tep tracks.csv ma cung thu muc co artists.csv thi cung hop nhat."""
    _ghi_hai_tep(tmp_path)
    bang = nap_du_lieu(tmp_path / "tracks.csv")
    assert bang["the_loai_chinh"].tolist() == ["Pop"]


def test_nap_du_lieu_nhan_dien_theo_cot_tracks(tmp_path: Path) -> None:
    """Ten tep la nhung luoc do giong tracks thi van nap duoc."""
    duong_dan = tmp_path / "du_lieu_bai_hat_moi.csv"
    duong_dan.write_text(
        TIEU_DE_TRACKS + "id_1,Bai_hat_1,60,210000,['id_Nghe_si_1'],1975\n",
        encoding="utf-8",
    )
    assert len(nap_du_lieu(duong_dan)) == 1


def test_nap_du_lieu_nhan_dien_theo_cot_artists(tmp_path: Path) -> None:
    """Ten tep la nhung luoc do giong artists thi van nap duoc."""
    duong_dan = tmp_path / "du_lieu_nghe_si_moi.csv"
    duong_dan.write_text(
        "id,followers,genres,name,popularity\nart_1,1000,['pop'],Nghe_si_1,55\n",
        encoding="utf-8",
    )
    assert len(nap_du_lieu(duong_dan)) == 1


def test_nap_du_lieu_thieu_cot_bat_buoc(tmp_path: Path) -> None:
    """Ca bien bat buoc: thieu cot phai phat ThieuCotError."""
    duong_dan = tmp_path / "tracks.csv"
    duong_dan.write_text("id\nid_1\n", encoding="utf-8")

    with pytest.raises(ThieuCotError):
        nap_du_lieu(duong_dan)


def test_nap_du_lieu_tep_khong_ton_tai(tmp_path: Path) -> None:
    """Ca bien: tep khong ton tai phai phat LoiDuLieuSpotify."""
    with pytest.raises(LoiDuLieuSpotify):
        nap_du_lieu(tmp_path / "tracks.csv")


def test_nap_du_lieu_ten_tep_khong_khop(tmp_path: Path) -> None:
    """Ca bien: luoc do khong khop nguon nao phai phat LoiCauHinhError."""
    duong_dan = tmp_path / "nguon_khac.csv"
    duong_dan.write_text("cot_la_1,cot_la_2\n1,2\n", encoding="utf-8")

    with pytest.raises(LoiCauHinhError):
        nap_du_lieu(duong_dan)


def test_nap_du_lieu_bang_rong(tmp_path: Path) -> None:
    """Ca bien bat buoc: bang tracks rong phai phat LoiDuLieuSpotify."""
    duong_dan = tmp_path / "tracks.csv"
    duong_dan.write_text(TIEU_DE_TRACKS, encoding="utf-8")
    with pytest.raises(LoiDuLieuSpotify):
        nap_du_lieu(duong_dan)


def test_nap_du_lieu_cot_toan_gia_tri_thieu(tmp_path: Path) -> None:
    """Ca bien bat buoc: cot bat buoc toan NaN phai phat LoiDuLieuSpotify."""
    duong_dan = tmp_path / "tracks.csv"
    duong_dan.write_text(
        TIEU_DE_TRACKS
        + "t1,Bai 1,,210000,['a1'],1980\n"
        + "t2,Bai 2,,180000,['a2'],1990\n",
        encoding="utf-8",
    )
    with pytest.raises(LoiDuLieuSpotify):
        nap_du_lieu(duong_dan)


# ---------- doc_cau_hinh ----------


def test_doc_cau_hinh_binh_thuong() -> None:
    """Doc duoc cau_hinh.yaml cua du an."""
    cau_hinh = doc_cau_hinh(GOC / "cau_hinh.yaml")
    assert "duong_dan" in cau_hinh


def test_doc_cau_hinh_tep_khong_ton_tai(tmp_path: Path) -> None:
    """Ca bien: khong co tep cau hinh phai phat LoiCauHinhError."""
    with pytest.raises(LoiCauHinhError):
        doc_cau_hinh(tmp_path / "khong_co.yaml")


def test_doc_cau_hinh_thieu_khoa(tmp_path: Path) -> None:
    """Ca bien: thieu muc bat buoc phai phat LoiCauHinhError."""
    duong_dan = tmp_path / "cau_hinh.yaml"
    duong_dan.write_text("du_an:\n  seed: 42\n", encoding="utf-8")

    with pytest.raises(LoiCauHinhError):
        doc_cau_hinh(duong_dan)


def test_doc_cau_hinh_tep_rong(tmp_path: Path) -> None:
    """Ca bien: tep cau hinh rong phai phat LoiCauHinhError."""
    duong_dan = tmp_path / "cau_hinh.yaml"
    duong_dan.write_text("", encoding="utf-8")

    with pytest.raises(LoiCauHinhError):
        doc_cau_hinh(duong_dan)


def test_doc_cau_hinh_sai_kieu_neu_ro_khoa(tmp_path: Path) -> None:
    """Ca bien: dpi khong phai so nguyen thi loi neu ro ten khoa."""
    noi_dung = (GOC / "cau_hinh.yaml").read_text(encoding="utf-8")
    duong_dan = tmp_path / "cau_hinh.yaml"
    duong_dan.write_text(noi_dung.replace("dpi: 150", "dpi: abc"), encoding="utf-8")

    with pytest.raises(LoiCauHinhError, match="bieu_do.dpi"):
        doc_cau_hinh(duong_dan)
