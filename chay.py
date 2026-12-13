"""Diem vao duy nhat cua chuong trinh: chay tung giai doan hoac toan bo quy trinh."""

import argparse
import json
import logging
import math
from pathlib import Path
import platform
import random
import sys
import time
from typing import Any

import numpy as np
import pandas as pd

GOC = Path(__file__).resolve().parent

logger = logging.getLogger("chay")

THU_TU_GIAI_DOAN = ["nap", "lam-sach", "phan-tich", "bieu-do"]
CAC_KHOA_TOM_TAT = [
    "nhom",
    "thanh_vien",
    "cau_hoi",
    "nguon_du_lieu",
    "so_dong_tho",
    "so_dong_sach",
    "thong_ke_lam_sach",
    "ket_qua",
    "hinh",
    "bang",
    "seed",
    "phien_ban_python",
    "thoi_gian_chay_giay",
]


def _them_src_vao_path() -> None:
    """Them thu muc src vao sys.path khi chay CLI hoac thuc thi main."""
    duong_src = str(GOC / "src")
    if duong_src not in sys.path:
        sys.path.insert(0, duong_src)


def sang_kieu_python(gia_tri: Any) -> Any:
    """Ep de quy gia tri numpy/pandas ve kieu nguyen thuy de ghi duoc ra JSON.

    Tham so:
        gia_tri: so, chuoi, Path, danh sach hoac tu dien (co the long nhau).

    Tra ve:
        Gia tri tuong ung chi gom dict, list, str, int, float, bool hoac None.
    """
    if isinstance(gia_tri, dict):
        return {str(khoa): sang_kieu_python(v) for khoa, v in gia_tri.items()}
    if isinstance(gia_tri, (list, tuple)):
        return [sang_kieu_python(v) for v in gia_tri]
    if isinstance(gia_tri, Path):
        return gia_tri.as_posix()
    if isinstance(gia_tri, np.generic):
        gia_tri = gia_tri.item()
    if isinstance(gia_tri, float) and math.isnan(gia_tri):
        return None
    return gia_tri


def duong_dan_tuong_doi(duong_dan: str | Path) -> str:
    """Doi duong dan thanh chuoi tuong doi so voi thu muc goc kho ma.

    Tham so:
        duong_dan: duong dan tuyet doi hoac tuong doi nam trong kho ma.

    Tra ve:
        Chuoi duong dan tuong doi (hoac duong dan POSIX neu nam ngoai thu muc goc).
    """
    duong_dan = Path(duong_dan)
    if duong_dan.is_absolute():
        try:
            duong_dan = duong_dan.relative_to(GOC)
        except ValueError:
            return duong_dan.as_posix()
    return duong_dan.as_posix()


def doc_tom_tat(duong_dan: Path) -> dict[str, Any]:
    """Doc tom_tat.json cua lan chay truoc; tra ve tu dien rong neu chua co.

    Tham so:
        duong_dan: duong dan tuyet doi toi ket_qua/tom_tat.json.

    Tra ve:
        Tu dien noi dung tom tat hien co.
    """
    if not duong_dan.exists():
        return {}
    with open(duong_dan, encoding="utf-8") as tep:
        return json.load(tep)


def ghi_tom_tat(duong_dan: Path, noi_dung: dict[str, Any]) -> None:
    """Ghi tom_tat.json (UTF-8, giu tieng Viet) voi du 13 khoa o cap ngoai cung.

    Tham so:
        duong_dan: duong dan tuyet doi toi ket_qua/tom_tat.json.
        noi_dung: tu dien can ghi; khoa thieu se duoc dien None.
    """
    day_du = {khoa: noi_dung.get(khoa) for khoa in CAC_KHOA_TOM_TAT}
    duong_dan.parent.mkdir(parents=True, exist_ok=True)
    with open(duong_dan, "w", encoding="utf-8") as tep:
        json.dump(sang_kieu_python(day_du), tep, ensure_ascii=False, indent=2)


def doc_du_lieu_sach(cau_hinh: dict[str, Any]) -> pd.DataFrame:
    """Doc bang du lieu sach da duoc giai doan lam-sach xuat ra.

    Tham so:
        cau_hinh: tu dien cau hinh co muc duong_dan.du_lieu_sach.

    Tra ve:
        Bang du lieu sach.

    Ngoai le:
        LoiDuLieuSpotify: khi chua chay giai doan lam-sach hoac thieu tep sach.
    """
    _them_src_vao_path()
    from spotify_the_loai.lop_co_so import LoiDuLieuSpotify

    duong_dan = GOC / cau_hinh["duong_dan"]["du_lieu_sach"]
    if not duong_dan.exists():
        raise LoiDuLieuSpotify(
            f"Chua co tep du lieu sach '{duong_dan.name}'; "
            "hay chay giai doan lam-sach truoc."
        )
    return pd.read_csv(duong_dan)


def danh_sach_nguon(cau_hinh: dict[str, Any]) -> list[dict[str, str]]:
    """Lay danh sach nguon du lieu tho tu cau_hinh.yaml hoac suy ra tu duong_dan.

    Tham so:
        cau_hinh: tu dien cau hinh.

    Tra ve:
        Danh sach tu dien {ten, loai, duong_dan} dung cho tom_tat.json.
    """
    if cau_hinh.get("nguon_du_lieu"):
        return list(cau_hinh["nguon_du_lieu"])
    duong_dan = cau_hinh["duong_dan"]
    return [
        {"ten": "tracks", "loai": "csv", "duong_dan": duong_dan["tracks_tho"]},
        {"ten": "artists", "loai": "csv", "duong_dan": duong_dan["artists_tho"]},
    ]


def nap_nguon(cau_hinh: dict[str, Any], ten: str) -> pd.DataFrame:
    """Nap mot nguon theo dung cau hinh duoc truyen qua --cau-hinh.

    Tham so:
        cau_hinh: tu dien cau hinh.
        ten: 'tracks' hoac 'artists'.

    Tra ve:
        Bang du lieu tho.
    """
    _them_src_vao_path()
    from spotify_the_loai.nap import NapArtistsCsv, NapTracksCsv

    lop_nap = {"tracks": NapTracksCsv, "artists": NapArtistsCsv}[ten]
    duong_dan = GOC / cau_hinh["duong_dan"][f"{ten}_tho"]
    return lop_nap(duong_dan, cau_hinh["cot_bat_buoc"][ten]).doc_du_lieu()


def giai_doan_nap(
    cau_hinh: dict[str, Any], bo_dem: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Nap tung nguon du lieu tho de kiem tra duong dan va luoc do cot.

    Tham so:
        cau_hinh: tu dien cau hinh.
        bo_dem: bo dem trong bo nho (dung khi chay tat-ca de tranh doc CSV hai lan).

    Tra ve:
        Tu dien cap nhat thong tin nguon du lieu tho cho tom_tat.json.
    """
    cac_nguon = danh_sach_nguon(cau_hinh)
    tong_dong = 0
    for nguon in cac_nguon:
        df = nap_nguon(cau_hinh, nguon["ten"])
        if bo_dem is not None:
            bo_dem[nguon["ten"]] = df
        tong_dong += len(df)
        logger.info(
            "Nap %s: vao=%d, ra=%d, loai=0 (so cot=%d)",
            nguon["ten"],
            len(df),
            len(df),
            df.shape[1],
        )
    return {"nguon_du_lieu": cac_nguon, "so_dong_tho": tong_dong}


def giai_doan_lam_sach(
    cau_hinh: dict[str, Any], bo_dem: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Nap hai nguon, hop nhat theo khoa nghe si, lam sach va luu vao data/processed/.

    Tham so:
        cau_hinh: tu dien cau hinh.
        bo_dem: bo dem trong bo nho neu giai doan nap vua chay truoc do.

    Tra ve:
        Tu dien cap nhat so_dong_tho, so_dong_sach va thong_ke_lam_sach.
    """
    _them_src_vao_path()
    from spotify_the_loai.hop_nhat import BoHopNhatSpotify
    from spotify_the_loai.lam_sach import BoLamSachSpotify

    duong_dan = cau_hinh["duong_dan"]
    df_tracks = (
        bo_dem["tracks"]
        if bo_dem is not None and "tracks" in bo_dem
        else nap_nguon(cau_hinh, "tracks")
    )
    df_artists = (
        bo_dem["artists"]
        if bo_dem is not None and "artists" in bo_dem
        else nap_nguon(cau_hinh, "artists")
    )
    so_dong_tho = len(df_tracks) + len(df_artists)

    # Hop nhat tracks va artists, luu ket qua trung gian vao data/interim/
    bo_hop_nhat = BoHopNhatSpotify(cau_hinh)
    df_hop_nhat = bo_hop_nhat.hop_nhat(df_tracks, df_artists)
    logger.info(
        "Hop nhat: vao_tracks=%d, vao_artists=%d, ra=%d, thong_ke=%s",
        len(df_tracks),
        len(df_artists),
        len(df_hop_nhat),
        bo_hop_nhat.thong_ke_khop,
    )

    trung_gian = GOC / duong_dan["du_lieu_trung_gian"]
    trung_gian.parent.mkdir(parents=True, exist_ok=True)
    df_hop_nhat.to_csv(trung_gian, index=False, encoding="utf-8")

    # Lam sach va luu ket qua vao data/processed/
    bo_lam_sach = BoLamSachSpotify(cau_hinh)
    df_sach = bo_lam_sach.lam_sach(df_hop_nhat)
    thong_ke = bo_lam_sach.thong_ke_lam_sach(df_hop_nhat, df_sach)

    tep_sach = GOC / duong_dan["du_lieu_sach"]
    tep_sach.parent.mkdir(parents=True, exist_ok=True)
    df_sach.to_csv(tep_sach, index=False, encoding="utf-8")

    if bo_dem is not None:
        bo_dem["df_sach"] = df_sach

    logger.info(
        "Lam sach: vao=%d, ra=%d, loai=%d, chi_tiet=%s",
        len(df_hop_nhat),
        len(df_sach),
        len(df_hop_nhat) - len(df_sach),
        thong_ke,
    )
    return {
        "so_dong_tho": so_dong_tho,
        "so_dong_sach": len(df_sach),
        "thong_ke_lam_sach": thong_ke,
    }


def giai_doan_phan_tich(
    cau_hinh: dict[str, Any], bo_dem: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Phan tich, xuat bang CSV vao ket_qua/bang/ va tra ve cac so lieu chinh.

    Tham so:
        cau_hinh: tu dien cau hinh.
        bo_dem: bo dem trong bo nho de chia se du lieu sach va bo phan tich.

    Tra ve:
        Tu dien cap nhat khoa ket_qua, bang va so_dong_sach.
    """
    _them_src_vao_path()
    from spotify_the_loai.phan_tich import BoPhanTichTheLoai

    df = (
        bo_dem["df_sach"]
        if bo_dem is not None and "df_sach" in bo_dem
        else doc_du_lieu_sach(cau_hinh)
    )
    bo = BoPhanTichTheLoai(df, cau_hinh)
    if bo_dem is not None:
        bo_dem["bo_phan_tich"] = bo
        bo_dem["so_dong_sach_dau_vao"] = len(df)

    thu_muc = GOC / cau_hinh["duong_dan"]["thu_muc_bang"]
    thu_muc.mkdir(parents=True, exist_ok=True)

    cac_bang = {
        "b1_pho_bien_theo_the_loai.csv": bo.bang_the_loai,
        "b2_bien_dong_thoi_luong.csv": bo.bang_bien_dong,
        "b3_thoi_luong_theo_thap_ky.csv": bo.bang_thap_ky,
    }
    danh_sach: list[str] = []
    for ten_tep, bang in cac_bang.items():
        duong_tep = thu_muc / ten_tep
        bang.to_csv(duong_tep, index=False, encoding="utf-8")
        danh_sach.append(duong_dan_tuong_doi(duong_tep))

    logger.info(
        "Phan tich: vao=%d, ra=%d, loai=%d",
        len(df),
        len(bo),
        len(df) - len(bo),
    )
    return {
        "so_dong_sach": len(df),
        "ket_qua": bo.ket_qua_tom_tat,
        "bang": danh_sach,
    }


def giai_doan_bieu_do(
    cau_hinh: dict[str, Any], bo_dem: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Ve bieu do .png vao ket_qua/hinh/ va tra ve danh sach duong dan tuong doi.

    Tham so:
        cau_hinh: tu dien cau hinh.
        bo_dem: bo dem trong bo nho chua BoPhanTichTheLoai neu vua chay phan-tich.

    Tra ve:
        Tu dien cap nhat khoa hinh.
    """
    _them_src_vao_path()
    from spotify_the_loai.bieu_do import BoVeBieuDoSpotify
    from spotify_the_loai.phan_tich import BoPhanTichTheLoai

    if bo_dem is not None and "bo_phan_tich" in bo_dem:
        bo_pt = bo_dem["bo_phan_tich"]
        so_dong_vao = int(bo_dem.get("so_dong_sach_dau_vao", len(bo_pt)))
    else:
        df = doc_du_lieu_sach(cau_hinh)
        bo_pt = BoPhanTichTheLoai(df, cau_hinh)
        so_dong_vao = len(df)

    thu_muc = GOC / cau_hinh["duong_dan"]["thu_muc_hinh"]
    thu_muc.mkdir(parents=True, exist_ok=True)
    bo_ve = BoVeBieuDoSpotify(bo_pt, int(cau_hinh["bieu_do"]["dpi"]))
    cac_hinh = bo_ve.ve_tat_ca(thu_muc)
    logger.info("Bieu do: vao=%d, xuat=%d hinh", so_dong_vao, len(cac_hinh))
    return {"hinh": [duong_dan_tuong_doi(hinh) for hinh in cac_hinh]}


GIAI_DOAN = {
    "nap": giai_doan_nap,
    "lam-sach": giai_doan_lam_sach,
    "phan-tich": giai_doan_phan_tich,
    "bieu-do": giai_doan_bieu_do,
}


def tao_bo_doc_tham_so() -> argparse.ArgumentParser:
    """Tao bo doc tham so dong lenh cho chay.py.

    Tra ve:
        Doi tuong ArgumentParser nhan --giai-doan va --cau-hinh.
    """
    bo_doc = argparse.ArgumentParser(description="Phan tich the loai nhac Spotify.")
    bo_doc.add_argument(
        "--giai-doan",
        choices=[*THU_TU_GIAI_DOAN, "tat-ca"],
        default="tat-ca",
        help="giai doan can chay (mac dinh: tat-ca)",
    )
    bo_doc.add_argument(
        "--cau-hinh",
        default="cau_hinh.yaml",
        help="duong dan tuong doi toi tep cau hinh tinh tu thu muc goc",
    )
    return bo_doc


def cau_hinh_nhat_ky(duong_dan: Path, che_do_ghi: str = "w") -> None:
    """Cau hinh logging ghi vao tep UTF-8 cho lan chay hien tai.

    Tham so:
        duong_dan: duong dan tuyet doi toi ket_qua/nhat_ky.log.
        che_do_ghi: 'w' khi chay tat-ca, 'a' khi chay tung giai doan le.
    """
    duong_dan.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        filename=duong_dan,
        filemode=che_do_ghi,
        encoding="utf-8",
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        force=True,
    )


def _dong_nhat_ky() -> None:
    """Dong sach cac handler cua root logger de tranh giu khoa tep tren Windows."""
    root_logger = logging.getLogger()
    for handler in list(root_logger.handlers):
        handler.flush()
        handler.close()
        root_logger.removeHandler(handler)


def chay_cac_giai_doan(
    ten_giai_doan: str, cau_hinh: dict[str, Any]
) -> dict[str, Any]:
    """Chay mot hoac nhieu giai doan, in dong [xong] sau moi giai doan.

    Tham so:
        ten_giai_doan: mot trong nap, lam-sach, phan-tich, bieu-do, tat-ca.
        cau_hinh: tu dien cau hinh.

    Tra ve:
        Tu dien gop cap nhat tu cac giai doan da chay.
    """
    can_chay = THU_TU_GIAI_DOAN if ten_giai_doan == "tat-ca" else [ten_giai_doan]
    # Dung bo dem trong bo nho khi chay tat-ca de khong doc lai CSV hai lan
    bo_dem: dict[str, Any] | None = {} if ten_giai_doan == "tat-ca" else None
    cap_nhat: dict[str, Any] = {}
    for ten in can_chay:
        bat_dau = time.perf_counter()
        logger.info("Bat dau giai doan %s", ten)
        cap_nhat.update(GIAI_DOAN[ten](cau_hinh, bo_dem))
        logger.info(
            "Xong giai doan %s sau %.2f giay",
            ten,
            time.perf_counter() - bat_dau,
        )
        print(f"[xong] {ten}")
    return cap_nhat


def main(argv: list[str] | None = None) -> int:
    """Doc tham so, chay giai doan va cap nhat tom_tat.json.

    Tham so:
        argv: danh sach tham so dong lenh; None thi lay tu sys.argv.

    Tra ve:
        Ma thoat: 0 khi thanh cong, khac 0 khi co loi.
    """
    _them_src_vao_path()
    from spotify_the_loai.cau_hinh import doc_cau_hinh
    from spotify_the_loai.lop_co_so import (
        LoiCauHinhError,
        LoiDuLieuSpotify,
        ThieuCotError,
    )

    tham_so = tao_bo_doc_tham_so().parse_args(argv)
    if not logger.handlers:
        logger.addHandler(logging.NullHandler())
    bat_dau = time.perf_counter()
    da_mo_nhat_ky = False

    try:
        duong_cau_hinh = Path(tham_so.cau_hinh)
        if not duong_cau_hinh.is_absolute():
            duong_cau_hinh = GOC / duong_cau_hinh

        cau_hinh = doc_cau_hinh(duong_cau_hinh)
        duong_dan = cau_hinh["duong_dan"]
        che_do = "w" if tham_so.giai_doan == "tat-ca" else "a"
        cau_hinh_nhat_ky(GOC / duong_dan["nhat_ky_log"], che_do)
        da_mo_nhat_ky = True

        du_an = cau_hinh["du_an"]
        thieu = [k for k in ("nhom", "thanh_vien", "cau_hoi") if k not in du_an]
        if thieu:
            raise LoiCauHinhError(f"{duong_cau_hinh.name}: muc du_an thieu {thieu}")
        seed = int(du_an["seed"])
        random.seed(seed)
        np.random.seed(seed)

        cap_nhat = chay_cac_giai_doan(tham_so.giai_doan, cau_hinh)

        duong_tom_tat = GOC / duong_dan["tom_tat_json"]
        # Khi chay tat-ca khoi tao tom_tat moi hoan toan de tranh vuong du lieu cu
        tom_tat = (
            {} if tham_so.giai_doan == "tat-ca" else doc_tom_tat(duong_tom_tat)
        )
        for khoa in ("nhom", "thanh_vien", "cau_hoi"):
            tom_tat[khoa] = du_an[khoa]
        tom_tat["seed"] = seed
        tom_tat["nguon_du_lieu"] = danh_sach_nguon(cau_hinh)
        tom_tat.update(cap_nhat)
        tom_tat["phien_ban_python"] = platform.python_version()
        tom_tat["thoi_gian_chay_giay"] = round(time.perf_counter() - bat_dau, 1)
        ghi_tom_tat(duong_tom_tat, tom_tat)
    except KeyError as loi:
        logger.error("Thieu khoa %s trong cau hinh hoac du lieu", loi)
        print(f"[loi] Thieu khoa {loi} trong cau hinh hoac du lieu", file=sys.stderr)
        return 1
    except (
        LoiCauHinhError,
        LoiDuLieuSpotify,
        ThieuCotError,
        ValueError,
        OSError,
    ) as loi:
        logger.error("Loi thuc thi: %s", loi)
        print(f"[loi] {type(loi).__name__}: {loi}", file=sys.stderr)
        return 1
    except Exception as loi:  # pylint: disable=broad-exception-caught
        logger.exception("Loi khong mong doi")
        print(f"[loi] {type(loi).__name__}: {loi}", file=sys.stderr)
        return 1
    finally:
        if da_mo_nhat_ky:
            _dong_nhat_ky()

    return 0


if __name__ == "__main__":
    _them_src_vao_path()
    sys.exit(main())