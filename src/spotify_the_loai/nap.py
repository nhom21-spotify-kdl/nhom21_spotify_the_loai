"""Cac lop va ham nap du lieu tho cua Spotify."""

from pathlib import Path
from typing import Any

import pandas as pd
from pandas.errors import EmptyDataError

from .cau_hinh import doc_cau_hinh
from .hop_nhat import BoHopNhatSpotify
from .lop_co_so import BoNapNguon, LoiCauHinhError, LoiDuLieuSpotify


class NapTracksCsv(BoNapNguon):
    """Doc tracks.csv, giu cot ma va ngay phat hanh o dang chuoi."""

    def doc_du_lieu(self) -> pd.DataFrame:
        """Doc tracks.csv va kiem tra luoc do bang.

        Tra ve:
            DataFrame cua tracks.csv, giu nguyen du lieu tho.

        Ngoai le:
            LoiDuLieuSpotify: khi khong co tep, tep rong hoac cot bat buoc toan thieu.
            ThieuCotError: khi thieu cot bat buoc.
        """
        bang = self._doc_csv({"id": str, "id_artists": str, "release_date": str})
        if "id" in bang.columns:
            bang["id"] = bang["id"].str.strip()
        if "release_date" in bang.columns:
            bang["release_date"] = bang["release_date"].str.strip()
        return bang


class NapArtistsCsv(BoNapNguon):
    """Doc artists.csv, giu ma nghe si va the loai o dang chuoi."""

    def doc_du_lieu(self) -> pd.DataFrame:
        """Doc artists.csv, bo dong thieu ma nghe si va dien '[]' cho the loai rong.

        Tra ve:
            DataFrame cua artists.csv da chuan hoa so bo.

        Ngoai le:
            LoiDuLieuSpotify: khi khong co tep, tep rong hoac cot bat buoc toan thieu.
            ThieuCotError: khi thieu cot bat buoc.
        """
        bang = self._doc_csv({"id": str, "genres": str})
        if "id" in bang.columns:
            bang["id"] = bang["id"].str.strip()
            hop_le = bang["id"].notna() & (bang["id"] != "")
            bang = bang.loc[hop_le].copy()
            self.kiem_tra_bang(bang)
        if "genres" in bang.columns:
            bang["genres"] = bang["genres"].fillna("[]").str.strip()
        return bang


def _nhan_dien_theo_cot(
    duong_dan: Path, cot_bat_buoc: dict[str, list[str]]
) -> BoNapNguon:
    """Nhan dien bo nap phu hop dua tren dong tieu de cua tep CSV.

    Tham so:
        duong_dan: duong dan toi tep CSV can doc.
        cot_bat_buoc: tu dien danh sach cot bat buoc cua tracks va artists.

    Tra ve:
        Doi tuong NapTracksCsv hoac NapArtistsCsv tuong ung.

    Ngoai le:
        LoiDuLieuSpotify: khi tep khong ton tai hoac rong hoan toan.
        LoiCauHinhError: khi luoc do cot khong khop tracks hay artists.
    """
    if not duong_dan.is_file():
        raise LoiDuLieuSpotify(f"Khong tim thay tep du lieu: {duong_dan}")
    try:
        cac_cot = set(pd.read_csv(duong_dan, nrows=0).columns)
    except EmptyDataError as loi:
        raise LoiDuLieuSpotify(f"Tep du lieu dang rong: {duong_dan}") from loi

    if "id_artists" in cac_cot or {"duration_ms", "release_date"} <= cac_cot:
        return NapTracksCsv(duong_dan, cot_bat_buoc["tracks"])
    if "genres" in cac_cot or "followers" in cac_cot:
        return NapArtistsCsv(duong_dan, cot_bat_buoc["artists"])
    raise LoiCauHinhError(f"{duong_dan.name} khong khop nguon nao trong cau hinh.")


def nap_theo_cau_hinh(
    duong_dan: str | Path, cau_hinh: dict[str, Any]
) -> pd.DataFrame:
    """Nap mot tep du lieu tho hoac hop nhat ca hai tep trong thu muc theo cau hinh.

    Tham so:
        duong_dan: duong dan toi tracks.csv, artists.csv hoac thu muc chua ca hai tep.
        cau_hinh: tu dien cau hinh da doc tu cau_hinh.yaml.

    Tra ve:
        DataFrame du lieu tho cua tep don le, hoac bang da hop nhat neu truyen thu muc.

    Ngoai le:
        LoiCauHinhError: khi ten tep va luoc do cot khong khop nguon nao.
        LoiDuLieuSpotify: khi khong co tep, tep rong hoac cot bat buoc toan thieu.
        ThieuCotError: khi thieu cot bat buoc.
    """
    duong_dan = Path(duong_dan)
    ten_tracks = Path(cau_hinh["duong_dan"]["tracks_tho"]).name
    ten_artists = Path(cau_hinh["duong_dan"]["artists_tho"]).name
    cot_bat_buoc = cau_hinh["cot_bat_buoc"]

    # Neu truyen thu muc thi doc dong thoi tracks va artists roi hop nhat
    if duong_dan.is_dir():
        tracks = NapTracksCsv(
            duong_dan / ten_tracks, cot_bat_buoc["tracks"]
        ).doc_du_lieu()
        artists = NapArtistsCsv(
            duong_dan / ten_artists, cot_bat_buoc["artists"]
        ).doc_du_lieu()
        return BoHopNhatSpotify(cau_hinh).hop_nhat(tracks, artists)

    if duong_dan.name == ten_tracks:
        bo_nap: BoNapNguon = NapTracksCsv(duong_dan, cot_bat_buoc["tracks"])
    elif duong_dan.name == ten_artists:
        bo_nap = NapArtistsCsv(duong_dan, cot_bat_buoc["artists"])
    else:
        bo_nap = _nhan_dien_theo_cot(duong_dan, cot_bat_buoc)
    return bo_nap.doc_du_lieu()


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Lop vo mong: nap mot tep CSV tho hoac hop nhat hai tep trong thu muc.

    Tham so:
        duong_dan: duong dan toi tracks.csv, artists.csv hoac thu muc chua ca hai tep.

    Tra ve:
        DataFrame du lieu tho cua tep don le, hoac bang da hop nhat neu truyen thu muc.

    Ngoai le:
        LoiCauHinhError: khi cau hinh sai hoac nguon du lieu khong hop le.
        LoiDuLieuSpotify: khi khong co tep, tep rong hoac cot bat buoc toan thieu.
        ThieuCotError: khi thieu cot bat buoc.
    """
    return nap_theo_cau_hinh(duong_dan, doc_cau_hinh())