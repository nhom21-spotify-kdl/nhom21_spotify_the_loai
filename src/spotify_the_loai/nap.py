"""Cac lop va ham nap du lieu tho cua Spotify."""

import logging
from pathlib import Path
from typing import Any

import pandas as pd
from pandas.errors import EmptyDataError

from .cau_hinh import doc_cau_hinh
from .hop_nhat import BoHopNhatSpotify
from .lop_co_so import BoNapNguon, LoiCauHinhError, LoiDuLieuSpotify

logger = logging.getLogger(__name__)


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
            self._ghi_nhan_loai(int((~hop_le).sum()), "thieu ma nghe si (id)")
            bang = bang.loc[hop_le].copy()
            self.kiem_tra_bang(bang)
        if "genres" in bang.columns:
            bang["genres"] = bang["genres"].fillna("[]").str.strip()
        return bang


class BoNapDuLieu:
    """Chon bo nap phu hop cho mot duong dan va hop nhat hai nguon khi du tep."""

    def __init__(self, cau_hinh: dict[str, Any]) -> None:
        """Khoi tao bo nap tu tu dien cau hinh.

        Tham so:
            cau_hinh: tu dien doc tu cau_hinh.yaml (can muc duong_dan, cot_bat_buoc).

        Ngoai le:
            LoiCauHinhError: khi cau hinh thieu muc duong_dan hoac cot_bat_buoc.
        """
        try:
            self._ten_tracks = Path(cau_hinh["duong_dan"]["tracks_tho"]).name
            self._ten_artists = Path(cau_hinh["duong_dan"]["artists_tho"]).name
            self._cot_bat_buoc: dict[str, list[str]] = cau_hinh["cot_bat_buoc"]
        except (KeyError, TypeError) as loi:
            raise LoiCauHinhError(
                f"Cau hinh thieu khoa {loi} trong muc duong_dan/cot_bat_buoc."
            ) from loi
        self._cau_hinh = cau_hinh

    def __repr__(self) -> str:
        """Tra ve bieu dien chuoi cua bo nap.

        Tra ve:
            Chuoi gom ten hai tep nguon theo cau hinh.
        """
        return f"BoNapDuLieu(tracks='{self._ten_tracks}', artists='{self._ten_artists}')"

    def tao_bo_nap(self, duong_dan: str | Path) -> BoNapNguon:
        """Chon lop nap theo ten tep, neu ten la thi theo dong tieu de cua tep.

        Tham so:
            duong_dan: duong dan toi mot tep CSV.

        Tra ve:
            Doi tuong NapTracksCsv hoac NapArtistsCsv tuong ung.

        Ngoai le:
            LoiDuLieuSpotify: khi tep khong ton tai hoac rong hoan toan.
            LoiCauHinhError: khi luoc do cot khong khop nguon nao.
        """
        duong_dan = Path(duong_dan)
        if duong_dan.name == self._ten_tracks:
            return NapTracksCsv(duong_dan, self._cot_bat_buoc["tracks"])
        if duong_dan.name == self._ten_artists:
            return NapArtistsCsv(duong_dan, self._cot_bat_buoc["artists"])

        if not duong_dan.is_file():
            raise LoiDuLieuSpotify(f"Khong tim thay tep du lieu: {duong_dan}")
        try:
            cac_cot = set(pd.read_csv(duong_dan, nrows=0).columns)
        except EmptyDataError as loi:
            raise LoiDuLieuSpotify(f"Tep du lieu dang rong: {duong_dan}") from loi
        if "id_artists" in cac_cot or {"duration_ms", "release_date"} <= cac_cot:
            return NapTracksCsv(duong_dan, self._cot_bat_buoc["tracks"])
        if "genres" in cac_cot or "followers" in cac_cot:
            return NapArtistsCsv(duong_dan, self._cot_bat_buoc["artists"])
        raise LoiCauHinhError(f"{duong_dan.name} khong khop nguon nao trong cau hinh.")

    def _hop_nhat_hai_tep(self, tep_tracks: Path, tep_artists: Path) -> pd.DataFrame:
        """Nap hai tep tracks va artists roi hop nhat theo khoa nghe si."""
        tracks = NapTracksCsv(tep_tracks, self._cot_bat_buoc["tracks"]).doc_du_lieu()
        artists = NapArtistsCsv(tep_artists, self._cot_bat_buoc["artists"]).doc_du_lieu()
        return BoHopNhatSpotify(self._cau_hinh).hop_nhat(tracks, artists)

    def nap(self, duong_dan: str | Path) -> pd.DataFrame:
        """Nap du lieu tu thu muc hoac tu mot tep.

        Thu muc: doc ca tracks va artists roi hop nhat. Tep tracks: neu cung thu muc co
        tep artists (ten theo cau hinh) thi hop nhat luon de bang co cot the_loai_chinh,
        neu khong thi tra ve bang tracks tho. Tep artists: tra ve bang artists tho.

        Tham so:
            duong_dan: thu muc chua hai tep, hoac duong dan toi mot tep CSV.

        Tra ve:
            DataFrame du lieu tho, hoac bang da hop nhat.

        Ngoai le:
            LoiCauHinhError: khi luoc do cot khong khop nguon nao.
            LoiDuLieuSpotify: khi khong co tep, tep rong hoac cot bat buoc toan thieu.
            ThieuCotError: khi thieu cot bat buoc.
        """
        duong_dan = Path(duong_dan)
        if duong_dan.is_dir():
            return self._hop_nhat_hai_tep(
                duong_dan / self._ten_tracks, duong_dan / self._ten_artists
            )

        bo_nap = self.tao_bo_nap(duong_dan)
        bang = bo_nap.doc_du_lieu()
        tep_artists = duong_dan.parent / self._ten_artists
        if isinstance(bo_nap, NapTracksCsv) and tep_artists.is_file():
            artists = NapArtistsCsv(
                tep_artists, self._cot_bat_buoc["artists"]
            ).doc_du_lieu()
            return BoHopNhatSpotify(self._cau_hinh).hop_nhat(bang, artists)
        if isinstance(bo_nap, NapTracksCsv):
            logger.warning(
                "Khong thay %s canh %s: tra ve bang tracks chua co the_loai_chinh.",
                self._ten_artists,
                duong_dan.name,
            )
        return bang


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Lop vo mong: nap du lieu tho tu thu muc hoac tu mot tep CSV.

    Truyen thu muc data/raw/ hoac tep tracks.csv (co artists.csv cung thu muc) thi
    nhan bang da hop nhat, du cot cho lam_sach, tong_hop, tra_loi_cau_hoi, ve_bieu_do.

    Tham so:
        duong_dan: thu muc chua hai tep, hoac duong dan toi tracks.csv/artists.csv.

    Tra ve:
        DataFrame du lieu tho cua tep don le, hoac bang da hop nhat.

    Ngoai le:
        LoiCauHinhError: khi cau hinh sai hoac nguon du lieu khong hop le.
        LoiDuLieuSpotify: khi khong co tep, tep rong hoac cot bat buoc toan thieu.
        ThieuCotError: khi thieu cot bat buoc.
    """
    return BoNapDuLieu(doc_cau_hinh()).nap(duong_dan)
