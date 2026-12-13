"""Lop co so: cac lop ngoai le rieng va lop truu tuong nap du lieu."""

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd


class LoiDuLieuSpotify(Exception):
    """Lop ngoai le goc cua du an, moi loi nghiep vu deu ke thua tu lop nay."""


class ThieuCotError(LoiDuLieuSpotify):
    """Bang du lieu thieu mot hoac nhieu cot bat buoc."""


class LoiCauHinhError(LoiDuLieuSpotify):
    """Tep cau hinh thieu khoa hoac co gia tri khong hop le."""


class BoNapNguon(ABC):
    """Lop truu tuong kiem tra tep va nap du lieu tho thanh DataFrame."""

    def __init__(self, duong_dan: str | Path, cot_bat_buoc: list[str]) -> None:
        """Khoi tao bo nap nhan duong dan va danh sach cot bat buoc.

        Tham so:
            duong_dan: duong dan toi tep du lieu.
            cot_bat_buoc: danh sach cac cot bat buoc trong tep.
        """
        self.duong_dan = Path(duong_dan)
        self.cot_bat_buoc = list(cot_bat_buoc)

    def kiem_tra_tep(self) -> None:
        """Kiem tra tep du lieu co ton tai tren dia hay khong.

        Tra ve:
            None.

        Ngoai le:
            LoiDuLieuSpotify: khi khong tim thay tep du lieu.
        """
        if not self.duong_dan.is_file():
            raise LoiDuLieuSpotify(f"Khong tim thay tep du lieu: {self.duong_dan}")

    def kiem_tra_bang(self, bang_du_lieu: pd.DataFrame) -> None:
        """Kiem tra bang khong rong, du cot bat buoc va khong co cot toan NaN.

        Tham so:
            bang_du_lieu: bang du lieu vua doc.

        Tra ve:
            None.

        Ngoai le:
            LoiDuLieuSpotify: khi bang rong hoac cot bat buoc toan gia tri thieu.
            ThieuCotError: khi thieu it nhat mot cot bat buoc.
        """
        if bang_du_lieu.empty:
            raise LoiDuLieuSpotify(f"Tep du lieu rong: {self.duong_dan}")

        thieu = [cot for cot in self.cot_bat_buoc if cot not in bang_du_lieu.columns]
        if thieu:
            raise ThieuCotError(f"{self.duong_dan} thieu cot: {thieu}")

        for cot in self.cot_bat_buoc:
            if bang_du_lieu[cot].isna().all():
                raise LoiDuLieuSpotify(
                    f"{self.duong_dan}: cot '{cot}' toan gia tri thieu."
                )

    def _doc_csv(self, kieu_cot: dict[str, object]) -> pd.DataFrame:
        """Kiem tra tep, doc CSV theo kieu cot chi dinh va kiem tra luoc do bang."""
        self.kiem_tra_tep()
        try:
            bang = pd.read_csv(self.duong_dan, dtype=kieu_cot, low_memory=False)
        except pd.errors.EmptyDataError as loi:
            raise LoiDuLieuSpotify(f"Tep du lieu rong: {self.duong_dan}") from loi
        self.kiem_tra_bang(bang)
        return bang

    @abstractmethod
    def doc_du_lieu(self) -> pd.DataFrame:
        """Doc tep va tra ve bang da kiem tra cot.

        Tra ve:
            DataFrame chua du lieu tho da chuan hoa so bo.
        """