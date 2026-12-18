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

KHOA_SO_NGUYEN = [
    ("du_an", "seed"),
    ("loc_thoi_gian", "nam_bat_dau"),
    ("loc_thoi_gian", "nam_ket_thuc"),
    ("bieu_do", "dpi"),
    ("phan_tich", "so_bai_toi_thieu"),
]

KHOA_CAP_SO = [
    ("loc_thoi_gian", "moc_qua_khu"),
    ("loc_thoi_gian", "moc_hien_tai"),
]


GOC_KHO = Path(__file__).resolve().parents[2]


def tim_cau_hinh_mac_dinh() -> Path:
    """Tim cau_hinh.yaml: uu tien thu muc dang chay, sau do thu muc goc kho ma.

    Tra ve:
        Duong dan toi tep cau hinh mac dinh.
    """
    tai_cho = Path("cau_hinh.yaml")
    return tai_cho if tai_cho.is_file() else GOC_KHO / "cau_hinh.yaml"


def _la_so_nguyen(gia_tri: object) -> bool:
    """Kiem tra gia tri la so nguyen that (bool khong duoc tinh la so nguyen)."""
    return isinstance(gia_tri, int) and not isinstance(gia_tri, bool)


def _kiem_tra_kieu(cau_hinh: dict[str, Any], ten_tep: str) -> None:
    """Kiem tra kieu cua cac khoa so; bao loi neu sai, neu ro tep va khoa."""
    for muc, khoa in KHOA_SO_NGUYEN:
        if isinstance(cau_hinh.get(muc), dict) and khoa in cau_hinh[muc]:
            if not _la_so_nguyen(cau_hinh[muc][khoa]):
                raise LoiCauHinhError(
                    f"{ten_tep}: '{muc}.{khoa}' phai la so nguyen "
                    f"(dang la {cau_hinh[muc][khoa]!r})."
                )
    for muc, khoa in KHOA_CAP_SO:
        if isinstance(cau_hinh.get(muc), dict) and khoa in cau_hinh[muc]:
            gia_tri = cau_hinh[muc][khoa]
            if not (
                isinstance(gia_tri, list)
                and len(gia_tri) == 2
                and all(_la_so_nguyen(nam) for nam in gia_tri)
            ):
                raise LoiCauHinhError(
                    f"{ten_tep}: '{muc}.{khoa}' phai la [nam_dau, nam_cuoi] "
                    f"(dang la {gia_tri!r})."
                )
    gioi_han = cau_hinh.get("gioi_han_popularity")
    if gioi_han is not None and not (
        isinstance(gioi_han, list)
        and len(gioi_han) == 2
        and all(isinstance(so, (int, float)) for so in gioi_han)
    ):
        raise LoiCauHinhError(
            f"{ten_tep}: 'gioi_han_popularity' phai la [min, max] (dang la {gioi_han!r})."
        )


def doc_cau_hinh(duong_dan: str | Path | None = None) -> dict[str, Any]:
    """Doc tep cau_hinh.yaml, kiem tra cac khoa bat buoc va kieu gia tri.

    Tham so:
        duong_dan: duong dan toi tep cau hinh YAML; None thi tu dong tim mac dinh.

    Tra ve:
        Tu dien cau hinh da duoc kiem tra.

    Ngoai le:
        LoiCauHinhError: khong co tep, sai cu phap YAML, thieu khoa bat buoc, gia tri sai kieu.
    """
    duong_dan = Path(duong_dan) if duong_dan is not None else tim_cau_hinh_mac_dinh()

    if not duong_dan.is_file():
        raise LoiCauHinhError(f"Khong tim thay tep cau hinh: {duong_dan}")

    try:
        with open(duong_dan, encoding="utf-8") as tep:
            cau_hinh = yaml.safe_load(tep)
    except yaml.YAMLError as loi:
        raise LoiCauHinhError(f"{duong_dan} sai cu phap YAML: {loi}") from loi

    if not isinstance(cau_hinh, dict):
        raise LoiCauHinhError(f"{duong_dan} rong hoac khong dung dinh dang.")

    for muc, cac_khoa in KHOA_BAT_BUOC.items():
        if muc not in cau_hinh:
            raise LoiCauHinhError(f"{duong_dan} thieu muc '{muc}'.")

        if not isinstance(cau_hinh[muc], dict) or not cau_hinh[muc]:
            raise LoiCauHinhError(
                f"{duong_dan}: muc '{muc}' rong hoac khong dung dinh dang."
            )

        khoa_thieu = [khoa for khoa in cac_khoa if khoa not in cau_hinh[muc]]
        if khoa_thieu:
            raise LoiCauHinhError(f"{duong_dan}: muc '{muc}' thieu khoa {khoa_thieu}.")

    _kiem_tra_kieu(cau_hinh, duong_dan.name)
    return cau_hinh
