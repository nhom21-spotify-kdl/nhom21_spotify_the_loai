"""Phan tich do pho bien trung vi va bien dong thoi luong theo nhom the loai."""

import logging
from abc import ABC, abstractmethod
from collections.abc import Iterable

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
MS_MOI_PHUT = 60_000.0
DO_RONG_THAP_KY = 10


class PhanTichCoSo(ABC):
    """Giao dien chung cho mot phep phan tich tren bang du lieu da loc.

    Moi lop con chi lo mot phep phan tich va tra ve mot bang ket qua.
    """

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
        """Tra ve so dong du lieu dang duoc phan tich."""
        return len(self._df)

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta lop va so dong dung de ghi nhat ky."""
        return f"{type(self).__name__}(so_dong={len(self)})"


class BoLocDuLieu:
    """Loc ban ghi theo giai doan va nhom the loai, dong thoi quy doi thoi luong sang phut."""

    def __init__(self, nam_bat_dau: int, nam_ket_thuc: int, loai_tru: Iterable[str]) -> None:
        """Khoi tao bo loc voi khoang nam va tap the loai bi loai tru.

        Tham so:
            nam_bat_dau: nam phat hanh som nhat duoc giu lai.
            nam_ket_thuc: nam phat hanh muon nhat duoc giu lai.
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
    def tu_cau_hinh(cls, cau_hinh: dict) -> "BoLocDuLieu":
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
        except KeyError as loi:
            raise LoiCauHinhError(f"Cau hinh thieu muc {loi}.") from loi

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
        """Khoang nam (bat dau, ket thuc) ma bo loc dang giu lai."""
        return self._nam_bat_dau, self._nam_ket_thuc

    def ap_dung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Kiem tra, loc va them cot thoi_luong_phut; khong sua bang dau vao.

        Tham so:
            df: bang du lieu da lam sach.

        Tra ve:
            Bang moi chi gom ban ghi hop le, kem cot thoi_luong_phut.

        Ngoai le:
            LoiDuLieuSpotify: khi bang rong, mot cot toan gia tri thieu,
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

        trong_giai_doan = df[COT_NAM].between(self._nam_bat_dau, self._nam_ket_thuc)
        bi_loai_tru = df[COT_THE_LOAI].isin(self._loai_tru)
        co_the_loai = df[COT_THE_LOAI].notna()
        giu_lai = trong_giai_doan & ~bi_loai_tru & co_the_loai

        df_loc = df.loc[giu_lai].copy()
        logger.info(
            "Loc du lieu: vao=%d, ra=%d, loai=%d (ngoai giai doan %d-%d: %d; "
            "the loai loai tru: %d; thieu the loai: %d)",
            len(df), len(df_loc), len(df) - len(df_loc),
            self._nam_bat_dau, self._nam_ket_thuc, int((~trong_giai_doan).sum()),
            int((trong_giai_doan & bi_loai_tru).sum()),
            int((trong_giai_doan & ~bi_loai_tru & ~co_the_loai).sum()),
        )
        if df_loc.empty:
            raise LoiDuLieuSpotify(
                "Khong con ban ghi hop le sau khi loc giai doan va nhom the loai."
            )

        ms = df_loc[COT_THOI_LUONG_MS].to_numpy(dtype=np.float64)
        df_loc[COT_THOI_LUONG_PHUT] = self.ms_sang_phut(ms)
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
        cot_thieu = [cot for cot in cot_nhom if cot not in self._df.columns]
        if not cot_nhom or cot_thieu:
            raise ThieuCotError(
                f"Cot nhom khong hop le hoac khong co trong bang: {cot_thieu or cot_nhom}."
            )

        bang = (
            self._df.groupby(cot_nhom, as_index=False)
            .agg(
                so_bai_hat=(COT_DO_PHO_BIEN, "count"),
                trung_vi_do_pho_bien=(COT_DO_PHO_BIEN, "median"),
                trung_vi_thoi_luong_phut=(COT_THOI_LUONG_PHUT, "median"),
            )
        )
        bang = bang[bang["so_bai_hat"] >= self._so_bai_toi_thieu]
        if bang.empty:
            raise LoiDuLieuSpotify(
                f"Khong nhom nao co tu {self._so_bai_toi_thieu} bai hat tro len."
            )
        return bang.sort_values(
            by=["trung_vi_do_pho_bien", *cot_nhom],
            ascending=[False] + [True] * len(cot_nhom),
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
        cls, df_loc: pd.DataFrame, cau_hinh: dict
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
            nam_dau, nam_cuoi = int(loc_tg["nam_bat_dau"]), int(loc_tg["nam_ket_thuc"])
        except KeyError as loi:
            raise LoiCauHinhError(f"Cau hinh thieu muc {loi}.") from loi
        moc_dau = loc_tg.get("moc_qua_khu", [nam_dau, nam_dau])
        moc_cuoi = loc_tg.get("moc_hien_tai", [nam_cuoi, nam_cuoi])
        return cls(df_loc, tuple(moc_dau), tuple(moc_cuoi))

    def _trung_vi_theo_moc(self, moc: tuple[int, int]) -> pd.Series:
        """Tinh thoi luong trung vi (phut) theo the loai trong mot moc thoi gian.

        Tham so:
            moc: (nam bat dau, nam ket thuc) cua moc can tinh.

        Tra ve:
            Series chi muc la the loai, gia tri la thoi luong trung vi.

        Ngoai le:
            LoiDuLieuSpotify: khi khong co ban ghi nao trong moc.
        """
        df_moc = self._df[self._df[COT_NAM].between(*moc)]
        if df_moc.empty:
            raise LoiDuLieuSpotify(f"Khong co du lieu trong moc thoi gian {moc}.")
        return df_moc.groupby(COT_THE_LOAI)[COT_THOI_LUONG_PHUT].median()

    def thuc_hien(self) -> pd.DataFrame:
        """Tinh phan tram thay doi thoi luong trung vi giua hai moc.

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

        cuoi = bang["trung_vi_moc_cuoi"].to_numpy(dtype=np.float64)
        phan_tram = (cuoi - dau) / dau
        bang["phan_tram_thay_doi"] = phan_tram * 100.0

        bang = bang.reset_index().rename(columns={"index": COT_THE_LOAI})
        return bang.sort_values(
            by=["phan_tram_thay_doi", COT_THE_LOAI], ascending=[False, True], na_position="last"
        ).reset_index(drop=True)

    def phan_phoi_hai_moc(self) -> pd.DataFrame:
        """Lay thoi luong tung bai hat o hai moc de ve bieu do hop so sanh phan phoi.

        Tra ve:
            Bang hai cot: 'moc' (nhan khoang nam) va 'thoi_luong_phut'.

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
                pd.DataFrame({"moc": nhan, COT_THOI_LUONG_PHUT: df_moc[COT_THOI_LUONG_PHUT]})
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
        cau_hinh: dict,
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
        self._bo_loc = bo_loc if bo_loc is not None else BoLocDuLieu.tu_cau_hinh(cau_hinh)
        self._df_loc = self._bo_loc.ap_dung(df_sach)
        self._bang_the_loai: pd.DataFrame | None = None
        self._bang_bien_dong: pd.DataFrame | None = None
        self._ket_qua: dict[str, object] | None = None

    def __len__(self) -> int:
        """Tra ve so ban ghi con lai sau khi loc."""
        return len(self._df_loc)

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta khoang nam va so ban ghi dang phan tich."""
        return f"BoPhanTichTheLoai(nam={self._bo_loc.khoang_nam}, so_dong={len(self)})"

    @property
    def bo_loc(self) -> BoLocDuLieu:
        """Doi tuong BoLocDuLieu dang dung de loc du lieu."""
        return self._bo_loc

    @property
    def cau_hinh(self) -> dict:
        """Ban sao tu dien cau hinh dang ap dung."""
        return dict(self._cau_hinh)

    @property
    def df_da_loc(self) -> pd.DataFrame:
        """Ban sao bang du lieu da loc, de ben ngoai khong sua duoc du lieu ben trong."""
        return self._df_loc.copy()

    @property
    def bang_the_loai(self) -> pd.DataFrame:
        """Bang thong ke theo the loai (tinh mot lan roi dung lai)."""
        if self._bang_the_loai is None:
            self._bang_the_loai = self.tinh_thong_ke_the_loai()
        return self._bang_the_loai

    @property
    def bang_bien_dong(self) -> pd.DataFrame:
        """Bang bien dong thoi luong giua hai moc (tinh mot lan roi dung lai)."""
        if self._bang_bien_dong is None:
            self._bang_bien_dong = self.tinh_bien_dong_hai_moc()
        return self._bang_bien_dong

    @property
    def bang_thap_ky(self) -> pd.DataFrame:
        """Thoi luong va do pho bien trung vi theo thap ky cua cac nhom the loai."""
        nhom = list(self.bang_the_loai[COT_THE_LOAI])
        return PhanTichThapKy(self._df_loc, nhom).thuc_hien()

    @property
    def phan_phoi_hai_moc(self) -> pd.DataFrame:
        """Thoi luong tung bai hat o hai moc, dung de ve bieu do hop."""
        return PhanTichBienDongThoiLuong.tu_cau_hinh(
            self._df_loc, self._cau_hinh
        ).phan_phoi_hai_moc()

    @property
    def ket_qua_tom_tat(self) -> dict[str, object]:
        """Ket qua tom tat (tu dong tinh neu chua chay), chi gom so va chuoi."""
        if self._ket_qua is None:
            self._ket_qua = self.phan_tich_tong_hop()
        return self._ket_qua

    def _so_bai_toi_thieu(self) -> int:
        """Doc so bai toi thieu moi nhom tu muc 'phan_tich' cua cau hinh (mac dinh 1)."""
        return int(self._cau_hinh.get("phan_tich", {}).get("so_bai_toi_thieu", 1))

    def tong_hop_theo(self, theo: list[str]) -> pd.DataFrame:
        """Tong hop so lieu theo cac cot duoc chi dinh.

        Tham so:
            theo: danh sach ten cot dung de nhom.

        Tra ve:
            Bang moi, moi dong la mot nhom, kem cac cot thong ke mo ta.

        Ngoai le:
            ThieuCotError: khi mot ten cot trong `theo` khong co trong bang.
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

    def phan_tich_tong_hop(self) -> dict[str, object]:
        """Chay toan bo phan tich va tra ve cac so lieu chinh (chi gom so va chuoi).

        Tra ve:
            Tu dien nhom pho bien nhat, it pho bien nhat, chenh lech va bien dong
            thoi luong hai moc cua hai nhom nay; ghi thang duoc vao tom_tat.json.

        Ngoai le:
            LoiDuLieuSpotify: khi nhom cao nhat hoac thap nhat thieu du lieu hai moc.
        """
        bang = self.bang_the_loai
        diem = bang["trung_vi_do_pho_bien"]
        cao = bang.loc[diem == diem.max(), COT_THE_LOAI]
        thap = bang.loc[diem == diem.min(), COT_THE_LOAI]
        ket_qua: dict[str, object] = {
            "nhom_pho_bien_nhat": ", ".join(cao),
            "diem_trung_vi_cao_nhat": float(diem.max()),
            "nhom_it_pho_bien_nhat": ", ".join(thap),
            "diem_trung_vi_thap_nhat": float(diem.min()),
            "chenh_lech_do_pho_bien": float(diem.max() - diem.min()),
        }
        bien_dong = self.bang_bien_dong.set_index(COT_THE_LOAI)
        for ten in [*cao, *thap]:
            if ten not in bien_dong.index:
                raise LoiDuLieuSpotify(f"Nhom {ten} khong co du lieu o ca hai moc.")
            for cot in ("trung_vi_moc_dau", "trung_vi_moc_cuoi", "phan_tram_thay_doi"):
                ket_qua[f"{cot} ({ten})"] = float(bien_dong.loc[ten, cot])
        logger.info("Ket qua phan tich tong hop tren %r", self)
        return ket_qua


def tong_hop(
    df: pd.DataFrame, theo: list[str], cau_hinh: dict | None = None
) -> pd.DataFrame:
    """Tong hop so lieu theo cac cot duoc chi dinh.

    Tham so:
        df: bang du lieu da lam sach.
        theo: danh sach ten cot dung de nhom.
        cau_hinh: tu dien cau hinh tuy chon; None thi doc tu cau_hinh.yaml.

    Tra ve:
        Bang moi, moi dong la mot nhom, kem cac cot thong ke mo ta.

    Ngoai le:
        ThieuCotError: khi mot ten cot trong `theo` khong co trong df.
    """
    cfg = cau_hinh if cau_hinh is not None else doc_cau_hinh()
    return BoPhanTichTheLoai(df, cfg).tong_hop_theo(theo)


def tra_loi_cau_hoi(
    df: pd.DataFrame, cau_hinh: dict | None = None
) -> dict[str, object]:
    """Tra loi cau hoi phan tich bang cac con so chinh.

    Tham so:
        df: bang du lieu da lam sach.
        cau_hinh: tu dien cau hinh tuy chon; None thi doc tu cau_hinh.yaml.

    Tra ve:
        Tu dien cac so lieu chinh, dung cho khoa "ket_qua" trong tom_tat.json.

    Ngoai le:
        LoiDuLieuSpotify: khi du lieu hoac cau hinh khong hop le.
    """
    cfg = cau_hinh if cau_hinh is not None else doc_cau_hinh()
    return BoPhanTichTheLoai(df, cfg).phan_tich_tong_hop()