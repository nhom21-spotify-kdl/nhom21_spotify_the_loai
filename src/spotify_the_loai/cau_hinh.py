"""Doc cau_hinh.yaml va kiem tra tinh day du cua cac khoa bat buoc."""

from pathlib import Path
from typing import Any

import yaml

from .lop_co_so import LoiCauHinhError


KHOA_BAT_BUOC = {
    "du_an": ["seed"],
    "duong_dan": [
        "tracks_tho",
        "artists_tho",
        "du_lieu_trung_gian",
        "du_lieu_sach",
        "thu_muc_hinh",
        "thu_muc_bang",
        "tom_tat_json",
        "nhat_ky_log",
    ],
    "loc_thoi_gian": ["nam_bat_dau", "nam_ket_thuc", "moc_qua_khu", "moc_hien_tai"],
    "cot_bat_buoc": ["tracks", "artists"],
    "quy_tac_hop_nhat": ["cach_lay_nghe_si", "loai_tru_khi_xep_hang"],
    "nhom_the_loai": [],
    "bieu_do": ["dpi"],
}


GOC_KHO = Path(__file__).resolve().parents[2]


def tim_cau_hinh_mac_dinh() -> Path:
    """Tim cau_hinh.yaml: uu tien thu muc dang chay, sau do thu muc goc kho ma.

    Tra ve:
        Duong dan toi tep cau hinh mac dinh.
    """
    tai_cho = Path("cau_hinh.yaml")
    return tai_cho if tai_cho.is_file() else GOC_KHO / "cau_hinh.yaml"


def doc_cau_hinh(duong_dan: str | Path | None = None) -> dict[str, Any]:
    """Doc tep cau_hinh.yaml va kiem tra cac khoa bat buoc.

    Tham so:
        duong_dan: duong dan toi tep cau hinh YAML; None thi tu dong tim mac dinh.

    Tra ve:
        Tu dien cau hinh da duoc kiem tra.

    Ngoai le:
        LoiCauHinhError: khi khong co tep, sai cu phap YAML hoac thieu khoa bat buoc.
    """
    duong_dan = Path(duong_dan) if duong_dan is not None else tim_cau_hinh_mac_dinh()

    if not duong_dan.is_file():
        raise LoiCauHinhError(f"Khong tim thay tep cau hinh: {duong_dan}")

    try:
        with open(duong_dan, encoding="utf-8") as f:
            cau_hinh = yaml.safe_load(f)
    except yaml.YAMLError as loi:
        raise LoiCauHinhError(f"{duong_dan} sai cu phap YAML: {loi}") from loi

    if not isinstance(cau_hinh, dict):
        raise LoiCauHinhError(f"{duong_dan} rong hoac khong dung dinh dang.")

    for key, cac_khoa in KHOA_BAT_BUOC.items():
        if key not in cau_hinh:
            raise LoiCauHinhError(f"{duong_dan} thieu muc '{key}'.")

        if not isinstance(cau_hinh[key], dict) or not cau_hinh[key]:
            raise LoiCauHinhError(
                f"{duong_dan}: muc '{key}' rong hoac khong dung dinh dang."
            )

        khoa_thieu = [khoa for khoa in cac_khoa if khoa not in cau_hinh[key]]
        if khoa_thieu:
            raise LoiCauHinhError(f"{duong_dan}: muc '{key}' thieu khoa {khoa_thieu}.")

    return cau_hinh