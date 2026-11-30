import sys
from pathlib import Path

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


def main() -> int:
    """Ham chinh khoi chay chuong trinh tu dong lenh."""
    duong_dan = lay_duong_dan_cau_hinh(sys.argv)
    chay_quy_trinh(duong_dan)
    return 0


if __name__ == "__main__":
    sys.exit(main())