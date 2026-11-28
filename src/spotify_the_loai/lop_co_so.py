"""Lop co so: Lop ngoai le rieng va lop truu tuong nap du lieu"""

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd


class LoiDuLieuSpotify(Exception):
    """Lop ngoai le goc cua du an, moi loi nghiep vu deu ke thua tu lop nay"""


class ThieuCotError(LoiDuLieuSpotify):
    """Bang du lieu thieu mot hoac nhieu cot bat buoc"""


class LoiCauHinhError(LoiDuLieuSpotify):
    """Tep cau hinh thieu khoa hoac co gia tri khong hop le"""


class BoNapNguon(ABC):
    """Kiem tra tep va nap du lieu tho thanh DataFrame"""

    def __init__(self, duong_dan: str | Path, cot_bat_buoc: list[str]) -> None:
        """Khoi tao bo nap nhan duong dan va danh sach cot tu ben ngoai
        
        Tham so:
            duong_dan: duong dan toi tep du lieu
            cot_bat_buoc: danh sach cac cot bat buoc trong tep
        """
        self.duong_dan = Path(duong_dan)
        self.cot_bat_buoc = cot_bat_buoc
        
    def kiem_tra_tep(self) -> None:
        """Kiem tra tep co ton tai. 
        
        Tra ve:
            None

        Ngoai le:
            LoiDuLieuSpotify khi khong tim thay tep
        """
        if not self.duong_dan.is_file():
            raise LoiDuLieuSpotify(f"Khong tim thay {self.duong_dan} !")
        
    def kiem_tra_cot(self, bang_du_lieu: pd.DataFrame) -> None:
        """Kiem tra bang da co du cot bat buoc
        
        Tham so:
            bang_du_lieu: bang du lieu vua doc

        Tra ve:
            None

        Ngoai le: 
            ThieuCotError khi co >= 1 cot bat buoc bi thieu
        """
        thieu = []
        for cot in self.cot_bat_buoc:
            if cot not in bang_du_lieu.columns:
                thieu.append(cot)
        if len(thieu) != 0:
            raise ThieuCotError(f"{self.duong_dan} thieu cot: {thieu} !")
        
    @abstractmethod
    def doc_du_lieu(self) -> pd.DataFrame:
        """Doc tep va tra ve bang da kiem tra cot
        
        Tra ve:
            DataFrame chua du lieu tho cua tep
        """
