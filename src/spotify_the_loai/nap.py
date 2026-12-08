"""Cac lop va ham nap du lieu tho cua Spotify."""

from pathlib import Path

import pandas as pd

from .cau_hinh import doc_cau_hinh
from .lop_co_so import BoNapNguon, LoiCauHinhError


class NapTracksCsv(BoNapNguon):
    """Doc tracks.csv, giu cot ma va ngay phat hanh o dang chuoi."""

    def doc_du_lieu(self) -> pd.DataFrame:
        """Doc tracks.csv va kiem tra bang.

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
        """Doc artists.csv va kiem tra bang.

        Tra ve:
            DataFrame cua artists.csv, giu nguyen du lieu tho.

        Ngoai le:
            LoiDuLieuSpotify: khi khong co tep, tep rong hoac cot bat buoc toan thieu.
            ThieuCotError: khi thieu cot bat buoc.
        """
        bang = self._doc_csv({"id": str, "genres": str})
        if "id" in bang.columns:
            bang["id"] = bang["id"].str.strip()
            bang = bang[bang["id"] != ""].copy()
            self.kiem_tra_bang(bang)
        if "genres" in bang.columns:
            bang["genres"] = bang["genres"].fillna("[]").str.strip()
        return bang


def nap_theo_cau_hinh(duong_dan: str | Path, cau_hinh: dict) -> pd.DataFrame:
    """Nap mot tep du lieu tho theo cau hinh duoc truyen vao.

    Tham so:
        duong_dan: duong dan toi tracks.csv hoac artists.csv.
        cau_hinh: tu dien cau hinh da doc tu cau_hinh.yaml.

    Tra ve:
        DataFrame du lieu tho cua tep do.

    Ngoai le:
        LoiCauHinhError: khi ten tep khong khop nguon nao trong cau hinh.
        LoiDuLieuSpotify: khi khong co tep, tep rong hoac cot bat buoc toan thieu.
        ThieuCotError: khi thieu cot bat buoc.
    """
    duong_dan = Path(duong_dan)
    ten_tracks = Path(cau_hinh["duong_dan"]["tracks_tho"]).name
    ten_artists = Path(cau_hinh["duong_dan"]["artists_tho"]).name
    cot_bat_buoc = cau_hinh["cot_bat_buoc"]

    if duong_dan.name == ten_tracks:
        bo_nap: BoNapNguon = NapTracksCsv(duong_dan, cot_bat_buoc["tracks"])
    elif duong_dan.name == ten_artists:
        bo_nap = NapArtistsCsv(duong_dan, cot_bat_buoc["artists"])
    else:
        raise LoiCauHinhError(f"{duong_dan.name} khong khop nguon nao trong cau hinh")
    return bo_nap.doc_du_lieu()


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nap mot tep du lieu tho, doc cau hinh tu cau_hinh.yaml.

    Tham so:
        duong_dan: duong dan toi tracks.csv hoac artists.csv.

    Tra ve:
        DataFrame du lieu tho cua tep do.

    Ngoai le:
        LoiCauHinhError: khi cau hinh sai hoac ten tep khong khop nguon nao.
        LoiDuLieuSpotify: khi khong co tep, tep rong hoac cot bat buoc toan thieu.
        ThieuCotError: khi thieu cot bat buoc.
    """
    return nap_theo_cau_hinh(duong_dan, doc_cau_hinh())