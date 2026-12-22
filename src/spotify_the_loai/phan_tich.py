"""Phan tich do pho bien trung vi va bien dong thoi luong theo nhom the loai."""

from abc import ABC, abstractmethod
from collections.abc import Iterable
import logging
from typing import Any

import numpy as np
import pandas as pd

from .cau_hinh import doc_cau_hinh
from .lop_co_so import LoiCauHinhError, LoiDuLieuSpotify, ThieuCotError

logger = logging.getLogger(__name__)

COT_NAM = "nam_phat_hanh"
COT_THE_LOAI = "the_loai_chinh"
COT_DO_PHO_BIEN = "popularity"
COT_THOI_LUONG_MS = "duration_ms"
COT_THOI_LUONG_PHUT = "thoi_luong_phut"
COT_BAT_BUOC = [COT_NAM, COT_THE_LOAI, COT_DO_PHO_BIEN, COT_THOI_LUONG_MS]
COT_BIEN_DONG = ["trung_vi_moc_dau", "trung_vi_moc_cuoi", "phan_tram_thay_doi"]
MS_MOI_PHUT = 60_000.0
DO_RONG_THAP_KY = 10
KHONG_DU_DU_LIEU = "khong_du_du_lieu_o_ca_hai_moc"


def _chuan_hoa_moc(moc: object, ten_muc: str) -> tuple[int, int]:
    """Kiem tra va chuyen mot moc thoi gian [nam_dau, nam_cuoi] sang tuple 2 so nguyen."""
    if not isinstance(moc, (list, tuple)) or len(moc) != 2:
        raise LoiCauHinhError(
            f"Muc '{ten_muc}' phai la danh sach gom dung 2 nam [nam_dau, nam_cuoi]."
        )
    try:
        return int(moc[0]), int(moc[1])
    except (TypeError, ValueError) as loi:
        raise LoiCauHinhError(
            f"Gia tri nam trong '{ten_muc}' khong hop le: {moc}."
        ) from loi


class PhanTichCoSo(ABC):
    """Giao dien chung cho mot phep phan tich tren bang du lieu da loc."""

    def __init__(self, df_loc: pd.DataFrame) -> None:
        """Nhan bang du lieu da loc de phan tich.

        Tham so:
            df_loc: bang du lieu da duoc BoLocDuLieu loc va quy doi.
        """
        self._df = df_loc

    @abstractmethod
    def thuc_hien(self) -> pd.DataFrame:
        """Chay phep phan tich va tra ve bang ket qua.

        Tra ve:
            Bang ket qua cua phep phan tich.
        """

    def __len__(self) -> int:
        """Tra ve so dong du lieu dang duoc phan tich.

        Tra ve:
            So dong cua bang da loc.
        """
        return len(self._df)

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta lop va so dong dung de ghi nhat ky.

        Tra ve:
            Chuoi dang TenLop(so_dong=...).
        """
        return f"{type(self).__name__}(so_dong={len(self)})"


class BoLocDuLieu:
    """Loc ban ghi theo giai doan va nhom the loai, dong thoi quy doi thoi luong sang phut."""

    def __init__(
        self, nam_bat_dau: int, nam_ket_thuc: int, loai_tru: Iterable[str]
    ) -> None:
        """Khoi tao bo loc voi khoang nam va tap the loai bi loai tru.

        Tham so:
            nam_bat_dau: nam phat hanh som nhat duoc giu lai (gom ca dau mut).
            nam_ket_thuc: nam phat hanh muon nhat duoc giu lai (gom ca dau mut).
            loai_tru: cac nhom the loai khong dua vao phan tich.

        Ngoai le:
            LoiCauHinhError: khi nam_bat_dau lon hon nam ket thuc.
        """
        if nam_bat_dau > nam_ket_thuc:
            raise LoiCauHinhError(
                f"Nam bat dau ({nam_bat_dau}) lon hon nam ket thuc ({nam_ket_thuc})."
            )
        self._nam_bat_dau = int(nam_bat_dau)
        self._nam_ket_thuc = int(nam_ket_thuc)
        self._loai_tru = frozenset(loai_tru)

    @classmethod
    def tu_cau_hinh(cls, cau_hinh: dict[str, Any]) -> "BoLocDuLieu":
        """Tao bo loc tu tu dien cau hinh doc tu cau_hinh.yaml.

        Tham so:
            cau_hinh: tu dien co muc 'loc_thoi_gian' va 'quy_tac_hop_nhat'.

        Tra ve:
            Doi tuong BoLocDuLieu da duoc thiet lap.

        Ngoai le:
            LoiCauHinhError: khi cau hinh thieu muc can thiet hoac khoang nam sai.
        """
        try:
            loc_tg = cau_hinh["loc_thoi_gian"]
            quy_tac = cau_hinh["quy_tac_hop_nhat"]
            return cls(
                nam_bat_dau=int(loc_tg["nam_bat_dau"]),
                nam_ket_thuc=int(loc_tg["nam_ket_thuc"]),
                loai_tru=quy_tac.get("loai_tru_khi_xep_hang", []),
            )
        except (KeyError, TypeError, ValueError) as loi:
            raise LoiCauHinhError(
                f"Cau hinh loc thoi gian khong hop le: {loi}."
            ) from loi

    @staticmethod
    def ms_sang_phut(ms: np.ndarray) -> np.ndarray:
        """Quy doi mang thoi luong tu mili giay sang phut bang phep chia vector hoa.

        Tham so:
            ms: mang so thuc thoi luong tinh bang mili giay.

        Tra ve:
            Mang thoi luong tinh bang phut, cung kich thuoc voi ms.
        """
        return ms / MS_MOI_PHUT

    @property
    def khoang_nam(self) -> tuple[int, int]:
        """Lay khoang nam ma bo loc dang giu lai.

        Tra ve:
            Bo hai so nguyen (nam_bat_dau, nam_ket_thuc).
        """
        return self._nam_bat_dau, self._nam_ket_thuc

    def ap_dung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Kiem tra, loc va them cot thoi_luong_phut; khong sua bang dau vao.

        Tham so:
            df: bang du lieu da lam sach.

        Tra ve:
            Bang moi chi gom ban ghi hop le, kem cot thoi_luong_phut.

        Ngoai le:
            LoiDuLieuSpotify: khi bang rong, cot toan thieu, sai kieu so
                hoac khong con ban ghi nao sau khi loc.
            ThieuCotError: khi bang thieu cot bat buoc.
        """
        if df is None or df.empty:
            raise LoiDuLieuSpotify("Bang du lieu dang rong, khong the phan tich.")

        cot_thieu = [cot for cot in COT_BAT_BUOC if cot not in df.columns]
        if cot_thieu:
            raise ThieuCotError(f"Bang thieu cot bat buoc: {', '.join(cot_thieu)}.")

        for cot in COT_BAT_BUOC:
            if df[cot].isna().all():
                raise LoiDuLieuSpotify(f"Cot '{cot}' toan gia tri thieu.")

        # Loc theo khoang nam (inclusive ca hai dau mut) va loai tru nhom 'Khac'
        nam_so = pd.to_numeric(df[COT_NAM], errors="coerce")
        trong_giai_doan = nam_so.between(self._nam_bat_dau, self._nam_ket_thuc)
        bi_loai_tru = df[COT_THE_LOAI].isin(self._loai_tru)
        co_the_loai = df[COT_THE_LOAI].notna()
        giu_lai = trong_giai_doan & ~bi_loai_tru & co_the_loai

        df_loc = df.loc[giu_lai].copy()
        logger.info(
            "Loc du lieu: vao=%d, ra=%d, loai=%d (ngoai giai doan %d-%d: %d; "
            "the loai loai tru: %d; thieu the loai: %d)",
            len(df),
            len(df_loc),
            len(df) - len(df_loc),
            self._nam_bat_dau,
            self._nam_ket_thuc,
            int((~trong_giai_doan).sum()),
            int((trong_giai_doan & bi_loai_tru).sum()),
            int((trong_giai_doan & ~bi_loai_tru & ~co_the_loai).sum()),
        )
        if df_loc.empty:
            raise LoiDuLieuSpotify(
                "Khong con ban ghi hop le sau khi loc giai doan va nhom the loai."
            )

        # Ep kieu so an toan truoc khi tinh toan vector hoa bang NumPy
        pop_so = pd.to_numeric(df_loc[COT_DO_PHO_BIEN], errors="coerce")
        ms_so = pd.to_numeric(df_loc[COT_THOI_LUONG_MS], errors="coerce")
        if pop_so.isna().any() or ms_so.isna().any():
            raise LoiDuLieuSpotify(
                "Cot 'popularity' hoac 'duration_ms' chua gia tri khong phai so hop le."
            )
        df_loc[COT_DO_PHO_BIEN] = pop_so
        df_loc[COT_THOI_LUONG_MS] = ms_so
        df_loc[COT_THOI_LUONG_PHUT] = self.ms_sang_phut(
            ms_so.to_numpy(dtype=np.float64)
        )
        return df_loc


class PhanTichDoPhoBien(PhanTichCoSo):
    """Tong hop so bai hat, trung vi do pho bien va thoi luong theo nhom."""

    def __init__(self, df_loc: pd.DataFrame, so_bai_toi_thieu: int = 1) -> None:
        """Khoi tao phep phan tich do pho bien.

        Tham so:
            df_loc: bang du lieu da loc va quy doi thoi luong.
            so_bai_toi_thieu: nhom co it bai hon muc nay bi bo khoi ket qua.

        Ngoai le:
            LoiCauHinhError: khi so_bai_toi_thieu nho hon 1.
        """
        if so_bai_toi_thieu < 1:
            raise LoiCauHinhError(
                f"so_bai_toi_thieu phai lon hon hoac bang 1 (nhan {so_bai_toi_thieu})."
            )
        super().__init__(df_loc)
        self._so_bai_toi_thieu = so_bai_toi_thieu

    def thuc_hien(self) -> pd.DataFrame:
        """Tong hop theo nhom the loai chinh.

        Tra ve:
            Bang xep giam dan theo trung vi do pho bien.
        """
        return self.tong_hop_theo([COT_THE_LOAI])

    def tong_hop_theo(self, cot_nhom: list[str]) -> pd.DataFrame:
        """Tong hop theo cac cot duoc chi dinh.

        Tham so:
            cot_nhom: danh sach ten cot dung de nhom.

        Tra ve:
            Bang moi, moi dong la mot nhom, xep giam dan theo trung vi do pho bien.

        Ngoai le:
            ThieuCotError: khi cot_nhom rong hoac co cot khong co trong bang.
            LoiDuLieuSpotify: khi khong nhom nao du so bai toi thieu.
        """
        # Khu trung ten cot trong cot_nhom (giu nguyen thu tu) de tranh loi groupby
        cot_nhom_duy_nhat = list(dict.fromkeys(cot_nhom))
        cot_thieu = [cot for cot in cot_nhom_duy_nhat if cot not in self._df.columns]
        if not cot_nhom_duy_nhat or cot_thieu:
            raise ThieuCotError(
                f"Cot nhom khong hop le hoac khong co trong bang: "
                f"{cot_thieu or cot_nhom_duy_nhat}."
            )

        # Dung groupby + named aggregation tinh so bai va trung vi (median)
        bang = self._df.groupby(cot_nhom_duy_nhat, as_index=False).agg(
            so_bai_hat=(COT_DO_PHO_BIEN, "count"),
            trung_vi_do_pho_bien=(COT_DO_PHO_BIEN, "median"),
            trung_vi_thoi_luong_phut=(COT_THOI_LUONG_PHUT, "median"),
        )
        bang = bang[bang["so_bai_hat"] >= self._so_bai_toi_thieu]
        if bang.empty:
            raise LoiDuLieuSpotify(
                f"Khong nhom nao co tu {self._so_bai_toi_thieu} bai hat tro len."
            )
        return bang.sort_values(
            by=["trung_vi_do_pho_bien", *cot_nhom_duy_nhat],
            ascending=[False] + [True] * len(cot_nhom_duy_nhat),
        ).reset_index(drop=True)


class PhanTichBienDongThoiLuong(PhanTichCoSo):
    """So sanh thoi luong trung vi cua tung the loai giua hai moc thoi gian."""

    def __init__(
        self,
        df_loc: pd.DataFrame,
        moc_dau: tuple[int, int],
        moc_cuoi: tuple[int, int],
    ) -> None:
        """Khoi tao phep so sanh hai moc.

        Tham so:
            df_loc: bang du lieu da loc va quy doi thoi luong.
            moc_dau: (nam bat dau, nam ket thuc) cua moc dau.
            moc_cuoi: (nam bat dau, nam ket thuc) cua moc cuoi.

        Ngoai le:
            LoiCauHinhError: khi mot moc co nam bat dau lon hon nam ket thuc.
        """
        super().__init__(df_loc)
        for moc in (moc_dau, moc_cuoi):
            if moc[0] > moc[1]:
                raise LoiCauHinhError(f"Moc thoi gian khong hop le: {moc}.")
        self._moc_dau = (int(moc_dau[0]), int(moc_dau[1]))
        self._moc_cuoi = (int(moc_cuoi[0]), int(moc_cuoi[1]))

    @classmethod
    def tu_cau_hinh(
        cls, df_loc: pd.DataFrame, cau_hinh: dict[str, Any]
    ) -> "PhanTichBienDongThoiLuong":
        """Tao phep so sanh tu cau hinh; thieu moc thi dung nam dau/cuoi cua giai doan.

        Tham so:
            df_loc: bang du lieu da loc va quy doi thoi luong.
            cau_hinh: tu dien cau hinh co muc 'loc_thoi_gian'.

        Tra ve:
            Doi tuong PhanTichBienDongThoiLuong da thiet lap hai moc.

        Ngoai le:
            LoiCauHinhError: khi cau hinh thieu nam bat dau/ket thuc hoac moc sai.
        """
        try:
            loc_tg = cau_hinh["loc_thoi_gian"]
            nam_dau = int(loc_tg["nam_bat_dau"])
            nam_cuoi = int(loc_tg["nam_ket_thuc"])
        except (KeyError, TypeError, ValueError) as loi:
            raise LoiCauHinhError(
                f"Cau hinh loc_thoi_gian khong hop le: {loi}."
            ) from loi
        moc_dau = _chuan_hoa_moc(
            loc_tg.get("moc_qua_khu", [nam_dau, nam_dau]), "moc_qua_khu"
        )
        moc_cuoi = _chuan_hoa_moc(
            loc_tg.get("moc_hien_tai", [nam_cuoi, nam_cuoi]), "moc_hien_tai"
        )
        return cls(df_loc, moc_dau, moc_cuoi)

    def _trung_vi_theo_moc(self, moc: tuple[int, int]) -> pd.Series:
        """Tinh thoi luong trung vi (phut) theo the loai trong mot moc thoi gian."""
        df_moc = self._df[self._df[COT_NAM].between(*moc)]
        if df_moc.empty:
            raise LoiDuLieuSpotify(f"Khong co du lieu trong moc thoi gian {moc}.")
        return df_moc.groupby(COT_THE_LOAI)[COT_THOI_LUONG_PHUT].median()

    def thuc_hien(self) -> pd.DataFrame:
        """Tinh phan tram thay doi thoi luong trung vi giua hai moc: (moi - cu) / cu * 100.

        Tra ve:
            Bang gom the loai, trung vi moc dau, trung vi moc cuoi va phan tram thay doi,
            xep giam dan theo phan tram thay doi.

        Ngoai le:
            LoiDuLieuSpotify: khi khong co the loai nao xuat hien o ca hai moc
                hoac co the loai co thoi luong trung vi moc dau <= 0.
        """
        bang = pd.DataFrame(
            {
                "trung_vi_moc_dau": self._trung_vi_theo_moc(self._moc_dau),
                "trung_vi_moc_cuoi": self._trung_vi_theo_moc(self._moc_cuoi),
            }
        ).dropna()
        if bang.empty:
            raise LoiDuLieuSpotify(
                "Khong co nhom the loai nao xuat hien o ca hai moc thoi gian de so sanh."
            )

        dau = bang["trung_vi_moc_dau"].to_numpy(dtype=np.float64)
        if np.any(dau <= 0):
            raise LoiDuLieuSpotify(
                "Co nhom the loai co thoi luong trung vi moc dau <= 0, "
                "khong the tinh ty le thay doi."
            )

        # Cong thuc chuan: phan tram thay doi = (moi - cu) / cu * 100
        cuoi = bang["trung_vi_moc_cuoi"].to_numpy(dtype=np.float64)
        bang["phan_tram_thay_doi"] = ((cuoi - dau) / dau) * 100.0

        bang.index.name = COT_THE_LOAI
        bang = bang.reset_index()
        return bang.sort_values(
            by=["phan_tram_thay_doi", COT_THE_LOAI],
            ascending=[False, True],
            na_position="last",
        ).reset_index(drop=True)

    def phan_phoi_hai_moc(self) -> pd.DataFrame:
        """Lay thoi luong tung bai hat o hai moc de ve bieu do hop so sanh phan phoi.

        Tra ve:
            Bang ba cot: 'moc', 'the_loai_chinh', 'thoi_luong_phut'.

        Ngoai le:
            LoiDuLieuSpotify: khi mot trong hai moc khong co ban ghi nao.
        """
        cac_phan = []
        for moc in (self._moc_dau, self._moc_cuoi):
            df_moc = self._df[self._df[COT_NAM].between(*moc)]
            if df_moc.empty:
                raise LoiDuLieuSpotify(f"Khong co du lieu trong moc thoi gian {moc}.")
            nhan = str(moc[0]) if moc[0] == moc[1] else f"{moc[0]}-{moc[1]}"
            cac_phan.append(
                pd.DataFrame(
                    {
                        "moc": nhan,
                        COT_THE_LOAI: df_moc[COT_THE_LOAI],
                        COT_THOI_LUONG_PHUT: df_moc[COT_THOI_LUONG_PHUT],
                    }
                )
            )
        return pd.concat(cac_phan, ignore_index=True)


class PhanTichThapKy(PhanTichCoSo):
    """Tinh do pho bien va thoi luong trung vi theo thap ky cho cac nhom the loai."""

    def __init__(self, df_loc: pd.DataFrame, nhom: list[str]) -> None:
        """Khoi tao phep phan tich theo thap ky.

        Tham so:
            df_loc: bang du lieu da loc va quy doi thoi luong.
            nhom: cac the loai can theo doi.
        """
        super().__init__(df_loc)
        self._nhom = list(nhom)

    def thuc_hien(self) -> pd.DataFrame:
        """Tinh so bai hat, trung vi do pho bien va thoi luong (phut) theo thap ky.

        Luu y: nam 2020 thuoc nhom thap_ky = 2020 (chi gom 1 nam don le).

        Tra ve:
            Bang gom thap_ky, the_loai_chinh, so_bai_hat, trung_vi_do_pho_bien,
            trung_vi_thoi_luong_phut.

        Ngoai le:
            LoiDuLieuSpotify: khi khong nhom nao co du lieu.
        """
        df_nhom = self._df[self._df[COT_THE_LOAI].isin(self._nhom)]
        if df_nhom.empty:
            raise LoiDuLieuSpotify(f"Khong co du lieu cho cac the loai {self._nhom}.")
        nam = df_nhom[COT_NAM].to_numpy(dtype=np.int64)
        bang = df_nhom.assign(thap_ky=(nam // DO_RONG_THAP_KY) * DO_RONG_THAP_KY)
        return (
            bang.groupby(["thap_ky", COT_THE_LOAI], as_index=False)
            .agg(
                so_bai_hat=(COT_DO_PHO_BIEN, "count"),
                trung_vi_do_pho_bien=(COT_DO_PHO_BIEN, "median"),
                trung_vi_thoi_luong_phut=(COT_THOI_LUONG_PHUT, "median"),
            )
            .sort_values(by=[COT_THE_LOAI, "thap_ky"])
            .reset_index(drop=True)
        )


class BoPhanTichTheLoai:
    """Dieu phoi bo loc va cac phep phan tich de tra loi cau hoi theo nhom the loai."""

    def __init__(
        self,
        df_sach: pd.DataFrame,
        cau_hinh: dict[str, Any],
        bo_loc: BoLocDuLieu | None = None,
    ) -> None:
        """Khoi tao bo phan tich: loc du lieu mot lan roi giu ban da loc.

        Tham so:
            df_sach: bang du lieu da lam sach.
            cau_hinh: tu dien tham so doc tu cau_hinh.yaml.
            bo_loc: bo loc co san; neu None thi tao tu cau_hinh.

        Ngoai le:
            LoiDuLieuSpotify: khi du lieu hoac cau hinh khong hop le.
            ThieuCotError: khi df_sach thieu cot bat buoc.
        """
        self._cau_hinh = cau_hinh
        self._bo_loc = (
            bo_loc if bo_loc is not None else BoLocDuLieu.tu_cau_hinh(cau_hinh)
        )
        self._df_loc = self._bo_loc.ap_dung(df_sach)
        self._bang_the_loai: pd.DataFrame | None = None
        self._bang_bien_dong: pd.DataFrame | None = None
        self._bang_thap_ky: pd.DataFrame | None = None
        self._ket_qua: dict[str, object] | None = None

    def __len__(self) -> int:
        """Tra ve so ban ghi con lai sau khi loc.

        Tra ve:
            So dong cua bang da loc dung de phan tich.
        """
        return len(self._df_loc)

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta khoang nam va so ban ghi dang phan tich.

        Tra ve:
            Chuoi dang BoPhanTichTheLoai(nam=..., so_dong=...).
        """
        return f"BoPhanTichTheLoai(nam={self._bo_loc.khoang_nam}, so_dong={len(self)})"

    @property
    def khoang_nam(self) -> tuple[int, int]:
        """Lay khoang nam bat dau va ket thuc cua giai doan phan tich.

        Tra ve:
            Bo hai so nguyen (nam_bat_dau, nam_ket_thuc).
        """
        return self._bo_loc.khoang_nam

    @property
    def moc_thoi_gian(self) -> tuple[list[int], list[int]]:
        """Lay hai moc thoi gian dung de so sanh bien dong thoi luong.

        Tra ve:
            Cap danh sach [nam_dau, nam_cuoi] cho moc qua khu va moc hien tai.

        Ngoai le:
            LoiCauHinhError: khi cau hinh thieu muc 'loc_thoi_gian'.
        """
        try:
            loc_tg = self._cau_hinh["loc_thoi_gian"]
            nam_dau = int(loc_tg["nam_bat_dau"])
            nam_cuoi = int(loc_tg["nam_ket_thuc"])
        except (KeyError, TypeError, ValueError) as loi:
            raise LoiCauHinhError(
                f"Cau hinh loc_thoi_gian khong hop le: {loi}."
            ) from loi
        moc_cu = list(
            _chuan_hoa_moc(loc_tg.get("moc_qua_khu", [nam_dau, nam_dau]), "moc_qua_khu")
        )
        moc_moi = list(
            _chuan_hoa_moc(
                loc_tg.get("moc_hien_tai", [nam_cuoi, nam_cuoi]), "moc_hien_tai"
            )
        )
        return moc_cu, moc_moi

    @property
    def bang_the_loai(self) -> pd.DataFrame:
        """Lay bang thong ke theo the loai (tinh mot lan roi luu dem).

        Tra ve:
            Bang DataFrame tong hop do pho bien va thoi luong theo the loai.
        """
        if self._bang_the_loai is None:
            self._bang_the_loai = self.tinh_thong_ke_the_loai()
        return self._bang_the_loai

    @property
    def bang_bien_dong(self) -> pd.DataFrame:
        """Lay bang bien dong thoi luong giua hai moc (tinh mot lan roi luu dem).

        Tra ve:
            Bang DataFrame so sanh thoi luong trung vi giua hai moc thoi gian; bang
            rong (du cot) neu khong nhom nao co du lieu o ca hai moc.
        """
        if self._bang_bien_dong is None:
            try:
                self._bang_bien_dong = self.tinh_bien_dong_hai_moc()
            except LoiDuLieuSpotify as loi:
                logger.warning("Khong tinh duoc bien dong hai moc: %s", loi)
                self._bang_bien_dong = pd.DataFrame(columns=[COT_THE_LOAI, *COT_BIEN_DONG])
        return self._bang_bien_dong

    @property
    def bang_thap_ky(self) -> pd.DataFrame:
        """Lay bang do pho bien va thoi luong trung vi theo thap ky (luu dem).

        Tra ve:
            Bang DataFrame gom so bai hat, trung vi do pho bien va thoi luong theo thap ky.
        """
        if self._bang_thap_ky is None:
            nhom = list(self.bang_the_loai[COT_THE_LOAI])
            self._bang_thap_ky = PhanTichThapKy(self._df_loc, nhom).thuc_hien()
        return self._bang_thap_ky

    @property
    def nhom_cao_nhat(self) -> list[str]:
        """Lay cac nhom co diem pho bien trung vi cao nhat (nhieu nhom neu dong hang).

        Tra ve:
            Danh sach ten nhom.
        """
        diem = self.bang_the_loai["trung_vi_do_pho_bien"]
        return list(self.bang_the_loai.loc[diem == diem.max(), COT_THE_LOAI])

    @property
    def nhom_thap_nhat(self) -> list[str]:
        """Lay cac nhom co diem pho bien trung vi thap nhat (nhieu nhom neu dong hang).

        Tra ve:
            Danh sach ten nhom.
        """
        diem = self.bang_the_loai["trung_vi_do_pho_bien"]
        return list(self.bang_the_loai.loc[diem == diem.min(), COT_THE_LOAI])

    @property
    def phan_phoi_hai_moc(self) -> pd.DataFrame:
        """Lay thoi luong tung bai hat o hai moc de ve bieu do hop.

        Tra ve:
            Bang DataFrame ba cot 'moc', 'the_loai_chinh', 'thoi_luong_phut'.
        """
        return PhanTichBienDongThoiLuong.tu_cau_hinh(
            self._df_loc, self._cau_hinh
        ).phan_phoi_hai_moc()

    @property
    def ket_qua_tom_tat(self) -> dict[str, object]:
        """Lay ket qua tom tat phan tich (tu dong tinh neu chua chay).

        Tra ve:
            Tu dien cac chi so chinh chi gom so va chuoi de ghi vao tom_tat.json.
        """
        if self._ket_qua is None:
            self._ket_qua = self.phan_tich_tong_hop()
        return self._ket_qua

    def _so_bai_toi_thieu(self) -> int:
        """Doc so bai toi thieu moi nhom tu muc 'phan_tich' cua cau hinh."""
        try:
            return int(self._cau_hinh["phan_tich"]["so_bai_toi_thieu"])
        except (KeyError, TypeError, ValueError) as loi:
            raise LoiCauHinhError(
                "Cau hinh thieu hoac sai gia tri 'phan_tich.so_bai_toi_thieu'."
            ) from loi

    def tong_hop_theo(self, theo: list[str]) -> pd.DataFrame:
        """Tong hop so lieu theo cac cot duoc chi dinh tren bang da loc.

        Bang da loc chi gom ban ghi trong khoang nam cua cau hinh va bo cac nhom trong
        'loai_tru_khi_xep_hang' (vi du Khac).

        Tham so:
            theo: danh sach ten cot dung de nhom.

        Tra ve:
            Bang moi, moi dong la mot nhom, kem so bai, trung vi do pho bien va thoi luong.

        Ngoai le:
            ThieuCotError: khi mot ten cot trong theo khong co trong bang.
            LoiDuLieuSpotify: khi khong nhom nao du so bai toi thieu.
        """
        return PhanTichDoPhoBien(
            self._df_loc, self._so_bai_toi_thieu()
        ).tong_hop_theo(theo)

    def tinh_thong_ke_the_loai(self) -> pd.DataFrame:
        """Tinh trung vi do pho bien va thoi luong phut theo tung nhom the loai.

        Tra ve:
            Bang tong hop gom ten the loai, so bai hat, trung vi do pho bien va thoi luong.
        """
        return PhanTichDoPhoBien(self._df_loc, self._so_bai_toi_thieu()).thuc_hien()

    def tinh_bien_dong_hai_moc(self) -> pd.DataFrame:
        """Tinh ty le phan tram thay doi thoi luong trung vi giua hai moc thoi gian.

        Tra ve:
            Bang so sanh thoi luong trung vi tai moc dau, moc cuoi va phan tram thay doi.
        """
        return PhanTichBienDongThoiLuong.tu_cau_hinh(
            self._df_loc, self._cau_hinh
        ).thuc_hien()

    def _gia_tri_bien_dong(self, cac_nhom: list[str], cot: str, so_le: int) -> object:
        """Lay mot cot cua bang bien dong cho mot hoac nhieu nhom (dong hang)."""
        bien_dong = self.bang_bien_dong.set_index(COT_THE_LOAI)
        gia_tri = {
            ten: round(float(bien_dong.loc[ten, cot]), so_le)
            if ten in bien_dong.index
            else KHONG_DU_DU_LIEU
            for ten in cac_nhom
        }
        if len(gia_tri) == 1:
            return next(iter(gia_tri.values()))
        return "; ".join(f"{ten}: {so}" for ten, so in gia_tri.items())

    def phan_tich_tong_hop(self) -> dict[str, object]:
        """Chay toan bo phan tich va tra ve cac so lieu chinh (chi gom so va chuoi).

        Khoa co dinh, khong phu thuoc ten nhom. Neu nhieu nhom dong hang, gia tri la
        chuoi 'Nhom A: x; Nhom B: y'. Nhom khong co du lieu o ca hai moc nhan gia tri
        'khong_du_du_lieu_o_ca_hai_moc'.

        Tra ve:
            Tu dien nhom pho bien nhat, it pho bien nhat, chenh lech va bien dong
            thoi luong hai moc cua hai nhom nay; ghi thang duoc vao tom_tat.json.
        """
        diem = self.bang_the_loai["trung_vi_do_pho_bien"]
        cao, thap = self.nhom_cao_nhat, self.nhom_thap_nhat
        ket_qua: dict[str, object] = {
            "nhom_pho_bien_nhat": "; ".join(cao),
            "diem_trung_vi_cao_nhat": round(float(diem.max()), 1),
            "nhom_it_pho_bien_nhat": "; ".join(thap),
            "diem_trung_vi_thap_nhat": round(float(diem.min()), 1),
            "chenh_lech_do_pho_bien": round(float(diem.max() - diem.min()), 1),
        }
        for vai_tro, cac_nhom in (("cao_nhat", cao), ("thap_nhat", thap)):
            ket_qua[f"thoi_luong_moc_dau_nhom_{vai_tro}_phut"] = self._gia_tri_bien_dong(
                cac_nhom, "trung_vi_moc_dau", 3
            )
            ket_qua[f"thoi_luong_moc_cuoi_nhom_{vai_tro}_phut"] = self._gia_tri_bien_dong(
                cac_nhom, "trung_vi_moc_cuoi", 3
            )
            ket_qua[f"phan_tram_thay_doi_nhom_{vai_tro}"] = self._gia_tri_bien_dong(
                cac_nhom, "phan_tram_thay_doi", 2
            )
        logger.info("Ket qua phan tich tong hop tren %r", self)
        return ket_qua


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Lop vo mong: tong hop so lieu theo cac cot duoc chi dinh.

    Tham so:
        df: bang du lieu da lam sach.
        theo: danh sach ten cot dung de nhom.

    Tra ve:
        Bang moi, moi dong la mot nhom, kem cac cot thong ke mo ta. Chi tinh tren
        ban ghi trong khoang nam cua cau hinh va bo cac nhom bi loai tru (Khac).

    Ngoai le:
        ThieuCotError: khi mot ten cot trong theo khong co trong df.
        LoiDuLieuSpotify: khi df rong hoac cot bat buoc toan gia tri thieu.
    """
    return BoPhanTichTheLoai(df, doc_cau_hinh()).tong_hop_theo(theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Lop vo mong: tra loi cau hoi phan tich bang cac con so chinh.

    Tham so:
        df: bang du lieu da lam sach.

    Tra ve:
        Tu dien cac so lieu chinh, dung cho khoa "ket_qua" trong tom_tat.json.

    Ngoai le:
        ThieuCotError: khi df thieu cot bat buoc.
        LoiDuLieuSpotify: khi du lieu hoac cau hinh khong hop le.
    """
    return BoPhanTichTheLoai(df, doc_cau_hinh()).phan_tich_tong_hop()
