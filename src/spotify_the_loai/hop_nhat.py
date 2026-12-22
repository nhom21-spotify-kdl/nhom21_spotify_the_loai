"""Mo-dun hop nhat du lieu bai hat (tracks) va nghe si (artists)."""

import ast
from functools import lru_cache
import logging
import re
from typing import Any

import pandas as pd

from .lop_co_so import LoiCauHinhError, LoiDuLieuSpotify, ThieuCotError

logger = logging.getLogger(__name__)


class BoHopNhatSpotify:
    """Hop nhat bang tracks voi bang artists va gan nhom the loai chinh cho moi bai."""

    COT_LOI_TRACKS = ("id", "id_artists")
    COT_LOI_ARTISTS = ("id", "genres")

    def __init__(self, cau_hinh: dict[str, Any]) -> None:
        """Khoi tao bo hop nhat tu tu dien cau hinh du an.

        Tham so:
            cau_hinh: tu dien tham so doc tu cau_hinh.yaml.

        Ngoai le:
            LoiCauHinhError: khi thieu muc 'nhom_the_loai' hoac 'quy_tac_hop_nhat'.
        """
        if not isinstance(cau_hinh, dict):
            raise LoiCauHinhError("Cau hinh phai la mot tu dien (dict).")
        if "nhom_the_loai" not in cau_hinh or "quy_tac_hop_nhat" not in cau_hinh:
            raise LoiCauHinhError(
                "Cau hinh thieu muc 'nhom_the_loai' hoac 'quy_tac_hop_nhat'."
            )

        self.cau_hinh = cau_hinh
        self._nhom_the_loai: dict[str, list[str]] = cau_hinh["nhom_the_loai"]
        self._ngoai_le: list[str] = [
            str(nl).lower() for nl in cau_hinh.get("ngoai_le_the_loai", [])
        ]
        quy_tac = cau_hinh["quy_tac_hop_nhat"]
        self._cach_lay_nghe_si: str = str(
            quy_tac.get("cach_lay_nghe_si", "nghe_si_dau_tien")
        )
        if self._cach_lay_nghe_si != "nghe_si_dau_tien":
            raise LoiCauHinhError(
                f"Khong ho tro cach_lay_nghe_si: {self._cach_lay_nghe_si}"
            )
        self._nhan_mac_dinh: str = str(
            quy_tac.get("nhan_mac_dinh_thieu_the_loai", "Khac")
        )
        # Moi nhom mot bieu thuc chinh quy khop tu khoa theo ranh gioi tu (\b),
        # tranh bat nham chuoi con nhu 'dancehall' (dance), 'piedmont' (edm)
        self._mau_nhom: dict[str, re.Pattern[str]] = {
            nhom: re.compile(
                r"\b(?:" + "|".join(re.escape(str(tk).lower()) for tk in tu_khoa) + r")\b"
            )
            for nhom, tu_khoa in self._nhom_the_loai.items()
            if tu_khoa
        }
        self._phan_loai_co_dem = lru_cache(maxsize=None)(self._phan_loai_chuoi)
        self._thong_ke_khop: dict[str, int] = {}

    def __repr__(self) -> str:
        """Tra ve bieu dien chuoi ngan gon cua doi tuong BoHopNhatSpotify.

        Tra ve:
            Chuoi mo ta so nhom the loai va nhan mac dinh.
        """
        return (
            f"BoHopNhatSpotify(so_nhom={len(self._nhom_the_loai)}, "
            f"nhan_mac_dinh='{self._nhan_mac_dinh}')"
        )

    @property
    def thong_ke_khop(self) -> dict[str, int]:
        """Tra ve thong ke so bai hat khop va khong khop khoa nghe si o lan chay gan nhat.

        Tra ve:
            Tu dien gom 'tong_bai_hat', 'khop_nghe_si', 'khong_khop_nghe_si'.
        """
        return dict(self._thong_ke_khop)

    @staticmethod
    def tach_nghe_si_dau_tien(chuoi_id_artists: object) -> str | None:
        """Tach ID nghe si chinh dau tien tu chuoi danh sach id_artists.

        Tham so:
            chuoi_id_artists: gia tri o cot id_artists (vi du "['id1', 'id2']").

        Tra ve:
            Chuoi ID nghe si dau tien, hoac None neu rong/thieu/sai dinh dang.
        """
        if chuoi_id_artists is None or pd.isna(chuoi_id_artists):
            return None
        try:
            # Dung ast.literal_eval vi chuoi danh sach cua Spotify dung nhay don
            danh_sach = ast.literal_eval(str(chuoi_id_artists))
        except (ValueError, SyntaxError):
            return None
        if isinstance(danh_sach, list) and len(danh_sach) > 0:
            id_dau = str(danh_sach[0]).strip()
            return id_dau if id_dau else None
        return None

    def phan_loai_the_loai(self, chuoi_genres: object) -> str:
        """Quy doi danh sach the loai tho cua nghe si ve mot nhom the loai chinh.

        Moi the loai tho duoc so khop tu khoa cua tung nhom theo ranh gioi tu; nhom
        khop voi nhieu the loai tho nhat duoc chon (da so), hoa thi uu tien nhom khai
        bao truoc trong cau_hinh.yaml.

        Tham so:
            chuoi_genres: gia tri o cot genres (vi du "['pop', 'dance pop']").

        Tra ve:
            Ten nhom the loai chiem da so, hoac nhan mac dinh neu khong khop nhom nao.
        """
        if chuoi_genres is None or pd.isna(chuoi_genres):
            return self._nhan_mac_dinh
        return self._phan_loai_co_dem(str(chuoi_genres))

    def _phan_loai_chuoi(self, chuoi_genres: str) -> str:
        """Phan loai mot chuoi genres (ket qua duoc luu dem theo chuoi)."""
        try:
            ds_genres = ast.literal_eval(chuoi_genres)
        except (ValueError, SyntaxError):
            return self._nhan_mac_dinh
        if not isinstance(ds_genres, list) or len(ds_genres) == 0:
            return self._nhan_mac_dinh

        so_phieu = dict.fromkeys(self._mau_nhom, 0)
        for the_loai in ds_genres:
            van_ban = str(the_loai).lower()
            # Xoa cac cum ngoai le (vi du 'grand rapids') truoc khi so khop
            for nl in self._ngoai_le:
                van_ban = van_ban.replace(nl, " ")
            for nhom, mau in self._mau_nhom.items():
                if mau.search(van_ban):
                    so_phieu[nhom] += 1

        nhieu_nhat = max(so_phieu.values(), default=0)
        if nhieu_nhat == 0:
            return self._nhan_mac_dinh
        # dict giu thu tu khai bao nen nhom dau tien dat so phieu cao nhat thang khi hoa
        return next(nhom for nhom, phieu in so_phieu.items() if phieu == nhieu_nhat)

    def _kiem_tra_dau_vao(
        self, tracks_df: pd.DataFrame, artists_df: pd.DataFrame
    ) -> None:
        """Kiem tra hai bang dau vao khong rong va du cot bat buoc (gom ca khoa ghep)."""
        if tracks_df is None or tracks_df.empty:
            raise LoiDuLieuSpotify("Bang tracks_df dang rong, khong the hop nhat.")
        if artists_df is None or artists_df.empty:
            raise LoiDuLieuSpotify("Bang artists_df dang rong, khong the hop nhat.")

        # Luon bao dam cac cot khoa ghep (id, id_artists, genres) duoc kiem tra
        cot_tracks = list(
            dict.fromkeys(
                [
                    *self.COT_LOI_TRACKS,
                    *self.cau_hinh.get("cot_bat_buoc", {}).get("tracks", []),
                ]
            )
        )
        cot_artists = list(
            dict.fromkeys(
                [
                    *self.COT_LOI_ARTISTS,
                    *self.cau_hinh.get("cot_bat_buoc", {}).get("artists", []),
                ]
            )
        )

        thieu_tracks = [c for c in cot_tracks if c not in tracks_df.columns]
        if thieu_tracks:
            raise ThieuCotError(f"Bang tracks_df thieu cot bat buoc: {thieu_tracks}")

        thieu_artists = [c for c in cot_artists if c not in artists_df.columns]
        if thieu_artists:
            raise ThieuCotError(f"Bang artists_df thieu cot bat buoc: {thieu_artists}")

    def hop_nhat(
        self, tracks_df: pd.DataFrame, artists_df: pd.DataFrame
    ) -> pd.DataFrame:
        """Hop nhat bang tracks va artists theo nghe si chinh dau tien.

        Tham so:
            tracks_df: bang du lieu bai hat tho.
            artists_df: bang du lieu nghe si tho.

        Tra ve:
            Bang DataFrame moi da ghep thong tin nghe si va cot 'the_loai_chinh'.

        Ngoai le:
            LoiDuLieuSpotify: khi mot trong hai bang dau vao bi rong.
            ThieuCotError: khi bang dau vao thieu cot bat buoc.
        """
        self._kiem_tra_dau_vao(tracks_df, artists_df)

        # Thao tac tren ban sao de khong lam bien doi DataFrame goc
        tracks_ban_sao = tracks_df.copy()
        tracks_ban_sao["id_nghe_si_chinh"] = tracks_ban_sao["id_artists"].apply(
            self.tach_nghe_si_dau_tien
        )

        # Chi loc nhung nghe si thuc su xuat hien trong tracks truoc khi phan loai
        id_can_tim = set(tracks_ban_sao["id_nghe_si_chinh"].dropna())
        artists_chuan = artists_df.dropna(subset=["id"]).copy()
        artists_chuan["id"] = artists_chuan["id"].astype(str).str.strip()
        artists_chuan = artists_chuan[artists_chuan["id"].isin(id_can_tim)]
        # Khu trung id nghe si de left merge giu dung quan he nhieu-mot
        artists_chuan = artists_chuan.drop_duplicates(subset=["id"], keep="first")
        artists_chuan["the_loai_chinh"] = artists_chuan["genres"].apply(
            self.phan_loai_the_loai
        )

        # Doi ten cac cot phu cua artists de tranh trung ten voi cot cua tracks
        cot_doi_ten = {"id": "_artist_id_tam"}
        if "name" in artists_chuan.columns:
            cot_doi_ten["name"] = "ten_nghe_si"
        if "popularity" in artists_chuan.columns:
            cot_doi_ten["popularity"] = "do_pho_bien_nghe_si"
        if "followers" in artists_chuan.columns:
            cot_doi_ten["followers"] = "luot_theo_doi_nghe_si"
        artists_chuan = artists_chuan.rename(columns=cot_doi_ten)

        cot_chon = ["_artist_id_tam", "genres", "the_loai_chinh"]
        for cot_phu in ("ten_nghe_si", "do_pho_bien_nghe_si", "luot_theo_doi_nghe_si"):
            if cot_phu in artists_chuan.columns:
                cot_chon.append(cot_phu)

        # Ghep trai (left merge) de giu toan bo tracks va dem chinh xac khoa mo coi
        ket_qua = tracks_ban_sao.merge(
            artists_chuan[cot_chon],
            how="left",
            left_on="id_nghe_si_chinh",
            right_on="_artist_id_tam",
        )

        so_khop = int(ket_qua["_artist_id_tam"].notna().sum())
        tong = len(ket_qua)
        khong_khop = tong - so_khop
        self._thong_ke_khop = {
            "tong_bai_hat": tong,
            "khop_nghe_si": so_khop,
            "khong_khop_nghe_si": khong_khop,
        }
        logger.info(
            "Hop nhat tracks-artists: tong=%d, khop=%d, khong_khop=%d",
            tong,
            so_khop,
            khong_khop,
        )

        ket_qua["the_loai_chinh"] = ket_qua["the_loai_chinh"].fillna(
            self._nhan_mac_dinh
        )
        return ket_qua.drop(columns=["_artist_id_tam"])
