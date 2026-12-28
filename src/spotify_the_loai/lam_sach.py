"""Mo-dun lam sach bang du lieu Spotify da hop nhat."""

from datetime import date
import logging
import re
from typing import Any

import pandas as pd

from .cau_hinh import doc_cau_hinh
from .lop_co_so import LoiCauHinhError, LoiDuLieuSpotify, ThieuCotError

logger = logging.getLogger(__name__)


class BoLamSachSpotify:
    """Lam sach bang Spotify da hop nhat va dem so muc da xu ly o moi buoc."""

    COT_ID = "id"
    COT_TEN = "name"
    COT_NGAY = "release_date"
    COT_POPULARITY = "popularity"
    COT_THOI_LUONG = "duration_ms"
    COT_GENRES = "genres"
    COT_THE_LOAI = "the_loai_chinh"
    COT_NAM = "nam_phat_hanh"
    CHUOI_GENRES_RONG = "[]"
    COT_LOI = (COT_ID, COT_NGAY, COT_POPULARITY, COT_THOI_LUONG)

    def __init__(self, cau_hinh: dict[str, Any]) -> None:
        """Khoi tao bo lam sach tu tu dien cau hinh du an.

        Tham so:
            cau_hinh: tu dien tham so doc tu cau_hinh.yaml.

        Ngoai le:
            LoiCauHinhError: khi cau hinh khong phai dict hoac thieu muc bat buoc.
        """
        if not isinstance(cau_hinh, dict):
            raise LoiCauHinhError("Cau hinh phai la mot tu dien (dict).")
        if "nhom_the_loai" not in cau_hinh or "quy_tac_hop_nhat" not in cau_hinh:
            raise LoiCauHinhError(
                "Cau hinh thieu muc 'nhom_the_loai' hoac 'quy_tac_hop_nhat'."
            )

        self.cau_hinh = cau_hinh
        self._nhom_the_loai: dict[str, list[str]] = cau_hinh["nhom_the_loai"]
        quy_tac = cau_hinh["quy_tac_hop_nhat"]
        self._nhan_mac_dinh: str = str(
            quy_tac.get("nhan_mac_dinh_thieu_the_loai", "Khac")
        )
        gioi_han = cau_hinh.get("gioi_han_popularity", [0, 100])
        if not isinstance(gioi_han, (list, tuple)) or len(gioi_han) != 2:
            raise LoiCauHinhError(
                "Muc 'gioi_han_popularity' phai gom 2 gia tri [min, max]."
            )
        self._pop_min = float(gioi_han[0])
        self._pop_max = float(gioi_han[1])
        self._cot_loi: list[str] = list(cau_hinh.get("cot_loi_lam_sach", self.COT_LOI))
        if self._pop_min > self._pop_max:
            raise LoiCauHinhError("gioi_han_popularity co min lon hon max.")
        self._ket_qua: pd.DataFrame | None = None
        # Bo dem cua lan lam sach gan nhat, kem bang dau vao de tai su dung trong thong ke
        self._lan_gan_nhat: tuple[pd.DataFrame, dict[str, int]] | None = None

    def __len__(self) -> int:
        """Tra ve so ban ghi cua ket qua lam sach lan chay gan nhat.

        Tra ve:
            So dong cua bang sach gan nhat, 0 neu chua chay.
        """
        return 0 if self._ket_qua is None else len(self._ket_qua)

    def __repr__(self) -> str:
        """Tra ve bieu dien chuoi ngan gon cua doi tuong BoLamSachSpotify.

        Tra ve:
            Chuoi gom so nhom the loai, nhan mac dinh va so ban ghi.
        """
        return (
            f"BoLamSachSpotify(so_nhom={len(self._nhom_the_loai)}, "
            f"nhan_mac_dinh='{self._nhan_mac_dinh}', so_ban_ghi={len(self)})"
        )

    @staticmethod
    def trich_nam(chuoi_ngay: object) -> int | None:
        """Trich nam phat hanh tu gia tri release_date va kiem tra lich hop le.

        Tham so:
            chuoi_ngay: gia tri dang 'YYYY', 'YYYY-MM' hoac 'YYYY-MM-DD'.

        Tra ve:
            Nam (so nguyen), hoac None neu thieu/sai dinh dang/ngay khong ton tai.
        """
        if chuoi_ngay is None or pd.isna(chuoi_ngay):
            return None
        if isinstance(chuoi_ngay, float) and chuoi_ngay.is_integer():
            chuoi_ngay = int(chuoi_ngay)
        khop = re.fullmatch(
            r"(\d{4})(?:-(\d{1,2})(?:-(\d{1,2}))?)?", str(chuoi_ngay).strip()
        )
        if khop is None:
            return None
        nam_s, thang_s, ngay_s = khop.groups()
        nam = int(nam_s)
        if thang_s is not None and not 1 <= int(thang_s) <= 12:
            return None
        if ngay_s is not None:
            # Kiem tra ngay lich thuc te (loai cac ngay vo ly nhu 2020-02-31)
            try:
                date(nam, int(thang_s), int(ngay_s))
            except ValueError:
                return None
        return nam

    @staticmethod
    def ep_kieu_so(df: pd.DataFrame, cac_cot: list[str]) -> pd.DataFrame:
        """Ep cac cot chi dinh sang kieu so; gia tri khong ep duoc thanh NaN.

        Tham so:
            df: bang du lieu (khong bi sua doi).
            cac_cot: ten cac cot can ep kieu (cot khong ton tai bi bo qua).

        Tra ve:
            Ban sao cua df voi cac cot da ep kieu so.
        """
        ket_qua = df.copy()
        for cot in cac_cot:
            if cot in ket_qua.columns:
                ket_qua[cot] = pd.to_numeric(ket_qua[cot], errors="coerce")
        return ket_qua

    @staticmethod
    def loai_thoi_luong_khong_duong(
        df: pd.DataFrame, cot_thoi_luong: str
    ) -> pd.DataFrame:
        """Loai cac dong co thoi luong <= 0 (giu NaN de buoc xu ly thieu xu ly sau).

        Tham so:
            df: bang du lieu (khong bi sua doi).
            cot_thoi_luong: ten cot thoi luong (vi du duration_ms).

        Tra ve:
            Ban sao cua df da loai cac dong thoi luong <= 0.

        Ngoai le:
            ThieuCotError: khi bang khong co cot thoi luong.
        """
        if cot_thoi_luong not in df.columns:
            raise ThieuCotError(f"Bang du lieu thieu cot bat buoc: {cot_thoi_luong}")
        so = pd.to_numeric(df[cot_thoi_luong], errors="coerce")
        return df[~(so <= 0)].copy()

    @staticmethod
    def loai_dong_thieu(df: pd.DataFrame, cac_cot: list[str]) -> pd.DataFrame:
        """Loai cac dong thieu gia tri o bat ky cot loi nao.

        Tham so:
            df: bang du lieu (khong bi sua doi).
            cac_cot: ten cac cot loi bat buoc phai co gia tri.

        Tra ve:
            Ban sao cua df da loai cac dong thieu gia tri o cac cot loi.

        Ngoai le:
            ThieuCotError: khi bang khong co mot trong cac cot loi.
        """
        thieu = [cot for cot in cac_cot if cot not in df.columns]
        if thieu:
            raise ThieuCotError(f"Bang du lieu thieu cot bat buoc: {thieu}")
        return df.dropna(subset=cac_cot).copy()

    @staticmethod
    def loai_trung_id(df: pd.DataFrame, cot_id: str) -> pd.DataFrame:
        """Loai cac dong trung ma bai hat, giu dong xuat hien dau tien.

        Tham so:
            df: bang du lieu (khong bi sua doi).
            cot_id: ten cot ma bai hat (vi du id).

        Tra ve:
            Ban sao cua df khong con dong trung ma.

        Ngoai le:
            ThieuCotError: khi bang khong co cot ma bai hat.
        """
        if cot_id not in df.columns:
            raise ThieuCotError(f"Bang du lieu thieu cot bat buoc: {cot_id}")
        return df.drop_duplicates(subset=[cot_id], keep="first").copy()

    def _nhan_hop_le(self) -> list[str]:
        """Tra ve cac nhan hop le: ten cac nhom trong cau hinh va nhan mac dinh."""
        return [*self._nhom_the_loai, self._nhan_mac_dinh]

    def _chuan_hoa_cot_the_loai(self, series: pd.Series) -> pd.Series:
        """Chuan hoa vector hoa cot the_loai_chinh (nhanh hon apply tung dong)."""
        tra_cuu = {ten.lower(): ten for ten in self._nhan_hop_le()}
        chuan = series.astype("string").str.strip().str.lower().map(tra_cuu)
        return chuan.fillna(self._nhan_mac_dinh).astype(object)

    @staticmethod
    def _mat_na_trung_noi_dung(
        df: pd.DataFrame, khoa_nd: list[str]
    ) -> pd.Series:
        """Xac dinh dong trung noi dung, chi xet dong co du gia tri khoa (khong NaN)."""
        du_khoa = df[khoa_nd].notna().all(axis=1)
        trung = pd.Series(False, index=df.index)
        if du_khoa.any():
            trung.loc[du_khoa] = df.loc[du_khoa].duplicated(
                subset=khoa_nd, keep="first"
            )
        return trung

    def _kiem_tra_dau_vao(self, df: pd.DataFrame) -> None:
        """Kiem tra bang khong rong, du cot loi va khong co cot loi toan NaN."""
        if df is None or df.empty:
            raise LoiDuLieuSpotify("Bang du lieu dang rong, khong the lam sach.")
        thieu_cot = [cot for cot in self._cot_loi if cot not in df.columns]
        if thieu_cot:
            raise ThieuCotError(f"Bang du lieu thieu cot bat buoc: {thieu_cot}")
        for cot in self._cot_loi:
            if df[cot].isna().all():
                raise LoiDuLieuSpotify(f"Cot bat buoc '{cot}' toan gia tri thieu.")

    @staticmethod
    def _ghi_buoc(ten_buoc: str, so_truoc: int, so_sau: int) -> int:
        """Ghi nhat ky so dong vao/ra/bi loai cua mot buoc va tra ve so dong bi loai."""
        logger.info(
            "lam_sach - %s: vao=%d ra=%d loai=%d", ten_buoc, so_truoc, so_sau, so_truoc - so_sau
        )
        return so_truoc - so_sau

    def _cac_buoc_lam_sach(self, df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
        """Chay lan luot cac buoc lam sach, tra ve bang ket qua va so dong loai moi buoc."""
        self._kiem_tra_dau_vao(df)
        dem: dict[str, int] = {}

        # Buoc 1: Ep kieu so cho popularity va duration_ms; trich nam tu release_date
        ket_qua = self.ep_kieu_so(df, [self.COT_POPULARITY, self.COT_THOI_LUONG])
        ket_qua[self.COT_NAM] = pd.to_numeric(
            ket_qua[self.COT_NGAY].apply(self.trich_nam), errors="coerce"
        )

        # Buoc 2: Loai cac dong thieu cot loi hoac ngay khong doc duoc
        so_truoc = len(ket_qua)
        ket_qua = self.loai_dong_thieu(ket_qua, [*self._cot_loi, self.COT_NAM])
        dem["thieu_hoac_sai_kieu"] = self._ghi_buoc(
            "loai dong thieu cot loi hoac ngay/so khong doc duoc", so_truoc, len(ket_qua)
        )

        # Buoc 3: Loai cac dong co thoi luong <= 0
        so_truoc = len(ket_qua)
        ket_qua = self.loai_thoi_luong_khong_duong(ket_qua, self.COT_THOI_LUONG)
        dem["thoi_luong_khong_duong"] = self._ghi_buoc(
            "loai thoi luong <= 0", so_truoc, len(ket_qua)
        )

        # Buoc 4: Loai cac dong co diem popularity nam ngoai mien hop le
        so_truoc = len(ket_qua)
        hop_le_pop = ket_qua[self.COT_POPULARITY].between(self._pop_min, self._pop_max)
        ket_qua = ket_qua.loc[hop_le_pop].copy()
        dem["popularity_ngoai_mien"] = self._ghi_buoc(
            f"loai popularity ngoai [{self._pop_min:.0f}, {self._pop_max:.0f}]",
            so_truoc,
            len(ket_qua),
        )

        # Buoc 5: Loai ban ghi trung ma bai hat (id)
        so_truoc = len(ket_qua)
        ket_qua = self.loai_trung_id(ket_qua, self.COT_ID)
        dem["trung_id"] = self._ghi_buoc("loai ban ghi trung ma id", so_truoc, len(ket_qua))

        # Buoc 6: Chuan hoa vector hoa cot nhan the_loai_chinh theo cau hinh
        if self.COT_THE_LOAI in ket_qua.columns and self._nhom_the_loai:
            ket_qua[self.COT_THE_LOAI] = self._chuan_hoa_cot_the_loai(
                ket_qua[self.COT_THE_LOAI]
            )
        ket_qua[self.COT_NAM] = ket_qua[self.COT_NAM].astype("int64")

        # Buoc 7: Loai ban ghi trung noi dung (bo qua dong co khoa la NaN)
        khoa_nd = [
            c for c in self.cau_hinh.get("khoa_trung_noi_dung", []) if c in ket_qua.columns
        ]
        dem["trung_noi_dung"] = 0
        if khoa_nd:
            so_truoc = len(ket_qua)
            trung_nd = self._mat_na_trung_noi_dung(ket_qua, khoa_nd)
            ket_qua = ket_qua.loc[~trung_nd].copy()
            dem["trung_noi_dung"] = self._ghi_buoc(
                f"loai ban ghi trung noi dung ({', '.join(khoa_nd)})", so_truoc, len(ket_qua)
            )
        return ket_qua.reset_index(drop=True), dem

    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach bang du lieu: trich nam, ep kieu so, loai dong xau va ban ghi trung.

        Tham so:
            df: bang du lieu da hop nhat (khong bi sua doi).

        Tra ve:
            Bang DataFrame moi da lam sach, co them cot 'nam_phat_hanh'.

        Ngoai le:
            LoiDuLieuSpotify: khi bang dau vao rong, cot loi toan gia tri thieu
                hoac khong con ban ghi nao sau khi lam sach.
            ThieuCotError: khi thieu cot bat buoc.
        """
        ket_qua, dem = self._cac_buoc_lam_sach(df)
        if ket_qua.empty:
            raise LoiDuLieuSpotify(
                "Khong con ban ghi hop le nao sau khi lam sach du lieu."
            )
        self._ket_qua = ket_qua
        self._lan_gan_nhat = (df, dem)
        return self._ket_qua.copy()

    def _dem_thieu(self, df: pd.DataFrame) -> int:
        """Dem so o thieu o cac cot loi dang co mat trong bang."""
        cot = [c for c in self._cot_loi if c in df.columns]
        return int(df[cot].isna().sum().sum()) if cot else 0

    def _dem_kieu_sai(self, df: pd.DataFrame) -> int:
        """Dem so gia tri sai kieu so hoac ngay khong chuan YYYY-MM-DD (khong dem trung)."""
        tong = 0
        for cot in (self.COT_POPULARITY, self.COT_THOI_LUONG):
            if cot in df.columns:
                so = pd.to_numeric(df[cot], errors="coerce")
                tong += int((df[cot].notna() & so.isna()).sum())
        if self.COT_NGAY in df.columns:
            co_ngay = df[self.COT_NGAY].notna()
            nam = df[self.COT_NGAY].apply(self.trich_nam)
            ngay_hong = co_ngay & nam.isna()
            ngay_rut_gon = (
                co_ngay
                & nam.notna()
                & ~df[self.COT_NGAY]
                .astype(str)
                .str.strip()
                .str.fullmatch(r"\d{4}-\d{2}-\d{2}")
            )
            tong += int((ngay_hong | ngay_rut_gon).sum())
        return tong

    def thong_ke_lam_sach(
        self, truoc: pd.DataFrame, sau: pd.DataFrame
    ) -> dict[str, int]:
        """Thong ke so muc da xu ly khi lam sach, tra ve dung 4 khoa so nguyen.

        Cach dem: 'gia_tri_thieu' = so o thieu o cot loi, name va genres (thieu hoac
        '[]'); 'ban_ghi_trung' = so dong bi loai vi trung id va trung noi dung, dem
        theo dung thu tu cac buoc cua lam_sach; 'kieu_sai' = so o popularity,
        duration_ms khong doc duoc thanh so va so o release_date khong o dang day du
        YYYY-MM-DD (phai doi ve nam); 'danh_muc_chuan_hoa' = so dong co nhan the
        loai bi doi hoac co danh sach genres tho duoc gom ve nhom.

        Tham so:
            truoc: bang truoc khi lam sach.
            sau: bang sau khi lam sach, phai la ket qua cua lam_sach(truoc).

        Tra ve:
            Tu dien gom 4 so nguyen: 'gia_tri_thieu', 'ban_ghi_trung',
            'kieu_sai', 'danh_muc_chuan_hoa'.

        Ngoai le:
            LoiDuLieuSpotify: khi tham so khong phai DataFrame, khi sau nhieu dong hon
                truoc hoac sau khong khop ket qua lam sach cua truoc.
            ThieuCotError: khi bang truoc thieu cot bat buoc.
        """
        if not isinstance(truoc, pd.DataFrame) or not isinstance(sau, pd.DataFrame):
            raise LoiDuLieuSpotify("Tham so truoc va sau phai la pandas DataFrame.")
        if self.COT_ID not in truoc.columns:
            raise ThieuCotError(f"Bang du lieu thieu cot bat buoc: {self.COT_ID}")
        if len(sau) > len(truoc):
            raise LoiDuLieuSpotify(
                "So dong sau lam sach khong duoc lon hon so dong truoc lam sach."
            )

        if self._lan_gan_nhat is not None and self._lan_gan_nhat[0] is truoc:
            # truoc chinh la bang vua lam sach: dung lai bo dem, khong chay lai cac buoc
            so_dong_sach, dem = len(self), self._lan_gan_nhat[1]
        else:
            ket_qua, dem = self._cac_buoc_lam_sach(truoc)
            so_dong_sach = len(ket_qua)
        if so_dong_sach != len(sau):
            raise LoiDuLieuSpotify(
                f"Bang 'sau' co {len(sau)} dong, khong khop ket qua lam sach "
                f"cua bang 'truoc' ({so_dong_sach} dong)."
            )

        # Dem so dong duoc chuan hoa danh muc the loai
        doi_nhan = pd.Series(False, index=truoc.index)
        if self.COT_THE_LOAI in truoc.columns and self._nhom_the_loai:
            goc = truoc[self.COT_THE_LOAI].fillna("").astype(str)
            moi = self._chuan_hoa_cot_the_loai(truoc[self.COT_THE_LOAI]).astype(str)
            doi_nhan = goc != moi
        co_the_loai_tho = pd.Series(False, index=truoc.index)
        if self.COT_GENRES in truoc.columns:
            genres = truoc[self.COT_GENRES]
            co_the_loai_tho = genres.notna() & (genres != self.CHUOI_GENRES_RONG)
        chuan_hoa = int((doi_nhan | co_the_loai_tho).sum())

        # Dem tong gia tri thieu (cot loi + name + genres thieu hoac rong '[]')
        thieu = self._dem_thieu(truoc)
        if self.COT_TEN in truoc.columns:
            thieu += int(truoc[self.COT_TEN].isna().sum())
        if self.COT_GENRES in truoc.columns:
            thieu += int(
                (
                    truoc[self.COT_GENRES].isna()
                    | (truoc[self.COT_GENRES] == self.CHUOI_GENRES_RONG)
                ).sum()
            )

        return {
            "gia_tri_thieu": thieu,
            "ban_ghi_trung": dem["trung_id"] + dem["trung_noi_dung"],
            "kieu_sai": self._dem_kieu_sai(truoc),
            "danh_muc_chuan_hoa": chuan_hoa,
        }


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lop vo mong: khoi tao BoLamSachSpotify tu cau_hinh.yaml va goi lam_sach.

    Tham so:
        df: bang du lieu da hop nhat.

    Tra ve:
        Bang DataFrame moi da lam sach.

    Ngoai le:
        LoiCauHinhError: khi cau hinh thieu khoa hoac khong hop le.
        LoiDuLieuSpotify: khi bang du lieu rong hoac cot loi toan gia tri thieu.
        ThieuCotError: khi thieu cot bat buoc.
    """
    return BoLamSachSpotify(doc_cau_hinh()).lam_sach(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Lop vo mong: khoi tao BoLamSachSpotify tu cau_hinh.yaml va goi thong_ke_lam_sach.

    Tham so:
        truoc: bang truoc khi lam sach.
        sau: bang sau khi lam sach.

    Tra ve:
        Tu dien 4 so nguyen thong ke qua trinh lam sach.

    Ngoai le:
        LoiCauHinhError: khi cau hinh thieu khoa hoac khong hop le.
        LoiDuLieuSpotify: khi tham so khong hop le.
        ThieuCotError: khi thieu cot bat buoc.
    """
    return BoLamSachSpotify(doc_cau_hinh()).thong_ke_lam_sach(truoc, sau)
