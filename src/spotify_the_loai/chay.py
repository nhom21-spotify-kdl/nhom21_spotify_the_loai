import json
import sys
from pathlib import Path

import pandas as pd
import yaml

from .hop_nhat import BoHopNhatSpotify
from .phan_tich import BoPhanTichTheLoai

"""Mo-dun giao dien dong lenh (CLI) dieu phoi quy trinh phan tich the loai Spotify."""

def lay_duong_dan_cau_hinh(ds_tham_so: list[str]) -> Path:
    """Lay duong dan tep cau hinh YAML tu tham so dong lenh hoac mac dinh."""
    if len(ds_tham_so) > 1:
        return Path(ds_tham_so[1])
    return Path("cau_hinh.yaml")

def chay_quy_trinh(duong_dan_cau_hinh: Path) -> None:
    """Kiem tra tep cau hinh va dieu phoi toan bo quy trinh xu ly."""
    if not duong_dan_cau_hinh.exists():
        raise FileNotFoundError(
            f"Khong tim thay tep cau hinh: {duong_dan_cau_hinh}"
        )

    print(f"Dang chay quy trinh voi cau hinh: {duong_dan_cau_hinh}")

    with open(duong_dan_cau_hinh, "r", encoding="utf-8") as tep:
        cau_hinh = yaml.safe_load(tep)
    duong_dan = cau_hinh["duong_dan"]
    tracks_df = pd.read_csv(duong_dan["tracks_tho"])
    artists_df = pd.read_csv(duong_dan["artists_tho"])

    bo_hop_nhat = BoHopNhatSpotify(cau_hinh)
    df_hop_nhat = bo_hop_nhat.hop_nhat(tracks_df, artists_df)

    tep_trung_gian = Path(duong_dan["du_lieu_trung_gian"])
    tep_trung_gian.parent.mkdir(parents=True, exist_ok=True)
    df_hop_nhat.to_csv(tep_trung_gian, index=False)
    df_sach = df_hop_nhat.copy()
    df_sach["nam_phat_hanh"] = pd.to_numeric(
        df_sach["release_date"].astype(str).str.slice(0, 4),
        errors="coerce",
    )

    df_sach = df_sach.dropna(
        subset=["nam_phat_hanh", "the_loai_chinh", "popularity", "duration_ms"]
    ).copy()
    df_sach["nam_phat_hanh"] = df_sach["nam_phat_hanh"].astype(int)
    df_sach["popularity"] = pd.to_numeric(df_sach["popularity"], errors="coerce")
    df_sach["duration_ms"] = pd.to_numeric(df_sach["duration_ms"], errors="coerce")
    df_sach = df_sach[
        df_sach["popularity"].notna()
        & df_sach["duration_ms"].notna()
        & (df_sach["duration_ms"] > 0)
    ].copy()

    tep_sach = Path(duong_dan["du_lieu_sach"])
    tep_sach.parent.mkdir(parents=True, exist_ok=True)
    df_sach.to_csv(tep_sach, index=False)
    
    bo_phan_tich = BoPhanTichTheLoai(df_sach, cau_hinh)
    ket_qua = bo_phan_tich.phan_tich_tong_hop()
    thu_muc_bang = Path(duong_dan["thu_muc_bang"])
    thu_muc_bang.mkdir(parents=True, exist_ok=True)
    bang_the_loai = ket_qua["bang_the_loai"]
    bang_bien_dong = ket_qua["bang_bien_dong"]
    bang_the_loai.to_csv(thu_muc_bang / "thong_ke_the_loai.csv", index=False)
    bang_bien_dong.to_csv(thu_muc_bang / "bien_dong_thoi_luong.csv", index=False)
    
    tom_tat = {
        "nhom_pho_bien_nhat": ket_qua["nhom_pho_bien_nhat"],
        "diem_trung_vi_cao_nhat": ket_qua["diem_trung_vi_cao_nhat"],
        "nhom_it_pho_bien_nhat": ket_qua["nhom_it_pho_bien_nhat"],
        "diem_trung_vi_thap_nhat": ket_qua["diem_trung_vi_thap_nhat"],
        "chenh_lech_do_pho_bien": ket_qua["chenh_lech_do_pho_bien"],
        "thong_ke_khop_nghe_si": bo_hop_nhat.thong_ke_khop,
        "bang_the_loai": bang_the_loai.to_dict(orient="records"),
        "bang_bien_dong": bang_bien_dong.to_dict(orient="records"),
    }
    tep_json = Path(duong_dan["tom_tat_json"])
    tep_json.parent.mkdir(parents=True, exist_ok=True)
    with open(tep_json, "w", encoding="utf-8") as tep:
        json.dump(tom_tat, tep, ensure_ascii=False, indent=2)
    print("Hoan tat phan tich va luu ket qua tai:", tep_json)

def main() -> int:
    """Ham chinh khoi chay chuong trinh tu dong lenh."""
    duong_dan = lay_duong_dan_cau_hinh(sys.argv)
    chay_quy_trinh(duong_dan)
    return 0


if __name__ == "__main__":
    sys.exit(main())