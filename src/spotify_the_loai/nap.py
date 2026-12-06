"""Cac lop va ham nap du lieu tho cua Spotify."""

from pathlib import Path

import pandas as pd

from .lop_co_so import BoNapNguon, LoiCauHinhError
from .cau_hinh import doc_cau_hinh


class NapTracksCsv(BoNapNguon):
    """Doc tracks va kiem tra luoc do cot cua tracks.csv"""

    def doc_du_lieu(self) -> pd.DataFrame:
        """Doc tracks.csv va kiem tra cot bat buoc.

        Tra ve:
            DataFrame cua tracks.csv

        Ngoai le:
            LoiDuLieuSpotify: khong tim thay tep
            ThieuCotError: thieu cot bat buoc        
        """
        self.kiem_tra_tep()
        bang_du_lieu = pd.read_csv(self.duong_dan)
        self.kiem_tra_cot(bang_du_lieu)
        return bang_du_lieu


class NapArtistsCsv(BoNapNguon):
    """Doc artists va kiem tra luoc do cot cua artists.csv"""

    def doc_du_lieu(self) -> pd.DataFrame:
        """Doc artists.csv va kiem tra cot bat buoc.

        Tra ve:
            DataFrame cua artists.csv

        Ngoai le:
            LoiDuLieuSpotify: khong tim thay tep
            ThieuCotError: thieu cot bat buoc        
        """
        self.kiem_tra_tep()
        bang_du_lieu = pd.read_csv(self.duong_dan)
        self.kiem_tra_cot(bang_du_lieu)
        return bang_du_lieu


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nap tep du lieu tho, chon lop nap theo ten trong cau hinh.
    
    Tham so:
        duong_dan: duong dan toi tracks.csv hoac artists.csv.
    
    Tra ve:
        DataFrame du lieu tho cua tep do.

    Ngoai le:
        LoiCauHinhError: khi ten tep khong khop nguon trong cau hinh.
        LoiDuLieuSpotify: khi khong tim thay tep.
        ThieuCotError: khi thieu cot bat buoc.
    """
    cau_hinh = doc_cau_hinh()
    duong_dan = Path(duong_dan)
    ten_tracks = Path(cau_hinh["duong_dan"]["tracks_tho"]).name
    ten_artists = Path(cau_hinh["duong_dan"]["artists_tho"]).name
    cot_bat_buoc = cau_hinh["cot_bat_buoc"]

    if duong_dan.name == ten_tracks:
        bo_nap = NapTracksCsv(duong_dan, cot_bat_buoc["tracks"])
    elif duong_dan.name == ten_artists:
        bo_nap = NapArtistsCsv(duong_dan, cot_bat_buoc["artists"])
    else:
        raise LoiCauHinhError(f"{duong_dan.name} khong khop nguon nao co trong du lieu")

    return bo_nap.doc_du_lieu()