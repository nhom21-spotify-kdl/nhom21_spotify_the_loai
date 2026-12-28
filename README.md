# Phân tích độ phổ biến và biến động thời lượng các thể loại âm nhạc trên Spotify (1970–2020)

Đồ án cuối kỳ môn **Python cho Khoa học Dữ liệu (MTH10605)** — **Nhóm 21** — Khoa Toán - Tin học, Trường Đại học Khoa học Tự nhiên, ĐHQG-HCM.

| STT | Họ và tên | MSSV | Phần phụ trách |
| :--- | :--- | :--- | :--- |
| 1 | Tô Nguyễn Thảo Ngọc | 25280029 | Mô-đun làm sạch (`lam_sach.py`, `test_lam_sach.py`), `BAO_CAO.pdf`. |
| 2 | Nguyễn Thị Yến Vy | 25280080 | Mô-đun phân tích (`phan_tich.py`, `test_phan_tich.py`), điểm vào CLI (`chay.py`, `test_chay.py`), `tu_dien_du_lieu.md`, đối chiếu `tom_tat.json`. |
| 3 | Vũ Thị Quỳnh Như | 25280089 | Hợp nhất và trực quan hóa (`hop_nhat.py`, `test_hop_nhat.py`, `bieu_do.py`, `test_bieu_do.py`), notebook khảo sát, `README.md`, `BAO_CAO.pdf`. |
| 4 | Lương Huỳnh Kỳ Anh | 25280092 | Lớp cơ sở và ngoại lệ (`lop_co_so.py`), cấu hình (`cau_hinh.py`, `cau_hinh.yaml`), nạp dữ liệu (`nap.py`, `test_nap.py`), `__init__.py`, `SLIDE.pdf`. |

## Cau hoi phan tich

Trong giai đoạn **1970–2020**, nhóm thể loại âm nhạc nào đạt điểm phổ biến trung vị cao nhất, chênh lệch bao nhiêu điểm so với nhóm thấp nhất (nếu đồng hạng thì xét tất cả các nhóm đồng hạng), và thời lượng trung vị (phút) của hai nhóm này thay đổi bao nhiêu phần trăm giữa thập niên 1970 (**1970–1979**) với giai đoạn **2010–2020**?

## Nguon du lieu

- **Bộ dữ liệu:** Spotify Dataset 1921–2020, 600k+ Tracks (tác giả: Yamac Eren Ay).
- **Liên kết tải gốc:** <https://www.kaggle.com/datasets/yamaerenay/spotify-dataset-19212020-600k-tracks> (cần đăng nhập Kaggle để tải).
- **Giấy phép:** CC0: Public Domain, theo mục License của trang Kaggle nêu trên.
- **Hai tệp nguồn có cấu trúc khác nhau, ghép với nhau theo khóa nghệ sĩ:**

| Tệp | Số dòng | Số cột | Dung lượng | Nội dung |
| :--- | ---: | ---: | ---: | :--- |
| `data/raw/tracks.csv` | 586.672 | 20 | 111.366.271 byte | Từng bài hát: `id`, `name`, `popularity`, `duration_ms`, `explicit`, `artists`, `id_artists`, `release_date` và 12 đặc trưng âm thanh. |
| `data/raw/artists.csv` | 1.162.095 | 5 | 64.893.749 byte | Từng nghệ sĩ: `id`, `followers`, `genres`, `name`, `popularity`. |

- **Số dòng thô của bảng phân tích:** 586.672 bài hát (`so_dong_tho` trong `tom_tat.json`). `artists.csv` (1.162.095 nghệ sĩ) là bảng tra cứu thể loại, khác đơn vị nên không cộng vào `so_dong_tho`.
- **Mốc thời gian:** cột `release_date` của `tracks.csv`, có ba dạng `YYYY`, `YYYY-MM`, `YYYY-MM-DD`.
- **Mã băm SHA-256** để kiểm tra tệp tải về đúng bản gốc:

| Tệp | SHA-256 |
| :--- | :--- |
| `tracks.csv` | `8a08c199bd93438783e915470ec3ea1142c1267f2da48b7d1315d2b9f5d39cf9` |
| `artists.csv` | `2d3e4987d59379dc615656772f24feeaa695515aeffc81d9eb2abb49c955740f` |

- **Từ điển dữ liệu:** kiểu dữ liệu, đơn vị và miền giá trị của từng cột nằm ở `tai_lieu/tu_dien_du_lieu.md`.
- Hai tệp dữ liệu thô đã có sẵn trong `data/raw/` của kho GitHub (`tracks.csv` được quản lý bằng **Git LFS**). Các thư mục sinh ra từ mã (`data/interim/`, `data/processed/`) không đưa lên GitHub (`.gitignore`).

## Cach chay

Thực hiện mọi bước dưới đây **tại thư mục gốc của kho mã** (thư mục chứa `chay.py`). Cần Python **3.12 trở lên**.

**Bước 0. Lấy mã nguồn và dữ liệu thô về máy**

```bash
git lfs install
git clone [https://github.com/nhom21-spotify-kdl/nhom21_spotify_the_loai.git](https://github.com/nhom21-spotify-kdl/nhom21_spotify_the_loai.git)
cd nhom21_spotify_the_loai

**Bước 1. Tạo và kích hoạt môi trường ảo**

```bash
python -m venv .venv
```

Windows (PowerShell):

```powershell
.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
source .venv/bin/activate
```

**Bước 2. Cài thư viện (phiên bản đã ghim)**

```bash
pip install -r requirements.txt
```

**Bước 3. Đặt dữ liệu thô vào `data/raw/`**

1. Hai tệp `data/raw/tracks.csv` và `data/raw/artists.csv` đã có sẵn trong kho. Cần cài **Git LFS** trước khi clone (`git lfs install`); nếu đã clone mà tệp `tracks.csv` chỉ là tệp trỏ nhỏ thì chạy `git lfs pull`.
2. Không cần tải lại từ Kaggle; chỉ kiểm tra mã băm để đảm bảo tệp đúng bản gốc:

```powershell
Get-FileHash data\raw\tracks.csv -Algorithm SHA256
Get-FileHash data\raw\artists.csv -Algorithm SHA256
```

```bash
sha256sum data/raw/tracks.csv data/raw/artists.csv
```

Đặt tệp đúng tên như trên; không mở bằng Excel rồi lưu lại, vì sẽ làm đổi dạng ngày tháng gốc.

**Bước 4. Chạy kiểm thử (không cần mạng, không cần dữ liệu thô)**

```bash
pytest -q
```

Kiểm thử chạy trên các tệp mẫu nhỏ trong `tests/du_lieu_mau/`.

**Bước 5. Chạy toàn bộ quy trình**

```bash
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

Kết quả mong đợi: màn hình in lần lượt bốn dòng rồi thoát với mã `0` (khoảng 1 phút, dưới 5 phút; cần khoảng 2 GB RAM trống):

```text
[xong] nap
[xong] lam-sach
[xong] phan-tich
[xong] bieu-do
```

Các tệp được sinh ra:

| Nhóm | Tệp |
| :--- | :--- |
| Dữ liệu trung gian và dữ liệu sạch | `data/interim/tracks_artists_merged.csv`, `data/processed/spotify_sach.csv` |
| Ba bảng kết quả | `ket_qua/bang/b1_pho_bien_theo_the_loai.csv`, `ket_qua/bang/b2_bien_dong_thoi_luong.csv`, `ket_qua/bang/b3_thoi_luong_theo_thap_ky.csv` |
| Bốn biểu đồ PNG (150 dpi) | `ket_qua/hinh/h1_pho_bien_theo_the_loai.png`, `ket_qua/hinh/h2_thoi_luong_hai_giai_doan.png`, `ket_qua/hinh/h3_phan_phoi_hai_moc.png`, `ket_qua/hinh/h4_thoi_luong_theo_thap_ky.png` |
| Tóm tắt và nhật ký | `ket_qua/tom_tat.json` (13 khóa, UTF-8), `ket_qua/nhat_ky.log` |

Tên các tệp bảng và hình lấy từ `cau_hinh.yaml` (mục `bang_ket_qua.ten_tep` và `bieu_do.ten_tep`). Mỗi lần chạy ghi đè `ket_qua/nhat_ky.log`, nên tệp này luôn là nhật ký của lần chạy gần nhất.

Chạy riêng từng giai đoạn (tùy chọn; giai đoạn sau cần đầu ra của giai đoạn trước):

```bash
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do
```

Các thông báo lỗi thường gặp (chương trình in một dòng `[loi] ...` và thoát với mã khác 0, không in truy vết):

| Thông báo | Nguyên nhân | Cách xử lý |
| :--- | :--- | :--- |
| `LoiDuLieuSpotify: Khong tim thay tep du lieu ...` | Thiếu hoặc sai tên tệp trong `data/raw/` | Đặt đúng `tracks.csv`, `artists.csv` (Bước 3). |
| `ThieuCotError: ... thieu cot ...` | Tệp CSV không đúng lược đồ cột | Tải lại tệp gốc từ Kaggle. |
| `LoiCauHinhError: cau_hinh.yaml: 'bieu_do.dpi' phai la so nguyen ...` | `cau_hinh.yaml` thiếu khóa hoặc sai kiểu giá trị (thông báo nêu đúng khóa) | Sửa khóa được nêu, đối chiếu với `cau_hinh.yaml` gốc. |
| `LoiDuLieuSpotify: Chua co tep du lieu sach ...` | Chạy `phan-tich` hoặc `bieu-do` trước `lam-sach` | Chạy `lam-sach` trước, hoặc dùng `tat-ca`. |

## Cau truc thu muc

```text
nhom21_spotify_the_loai/
├── README.md                      # Tài liệu này
├── PHAN_CONG.md                   # Bảng phân công và số commit từng thành viên
├── requirements.txt               # Thư viện phụ thuộc, ghim phiên bản (pip freeze)
├── cau_hinh.yaml                  # Đường dẫn, mốc thời gian, nhóm thể loại, seed, dpi
├── chay.py                        # Điểm vào duy nhất của chương trình
├── .gitignore                     # Loại data/interim/, data/processed/, .venv/, __pycache__/
├── data/
│   ├── raw/                       # Dữ liệu gốc, chỉ đọc: tracks.csv, artists.csv
│   ├── external/                  # Bảng tra cứu ngoài (đề tài không dùng; thư mục rỗng có .gitkeep)
│   ├── interim/                   # Sinh ra từ mã: bảng sau hợp nhất
│   └── processed/                 # Sinh ra từ mã: bảng sạch dùng cho phân tích
├── src/
│   └── spotify_the_loai/
│       ├── __init__.py            # Xuất 6 hàm công khai
│       ├── cau_hinh.py            # Đọc và kiểm tra cau_hinh.yaml
│       ├── lop_co_so.py           # Các lớp ngoại lệ và lớp trừu tượng BoNapNguon
│       ├── nap.py                 # Hai lớp nạp CSV, lớp BoNapDuLieu và hàm nap_du_lieu
│       ├── hop_nhat.py            # Ghép tracks với artists, gán nhóm thể loại
│       ├── lam_sach.py            # Làm sạch và thống kê làm sạch
│       ├── phan_tich.py           # Lọc, tổng hợp, trả lời câu hỏi
│       └── bieu_do.py             # Vẽ bốn biểu đồ PNG
├── tests/
│   ├── du_lieu_mau/               # Tệp mẫu nhỏ (dưới 100 KB) cho kiểm thử
│   ├── test_nap.py
│   ├── test_hop_nhat.py
│   ├── test_lam_sach.py
│   ├── test_phan_tich.py
│   ├── test_bieu_do.py
│   └── test_chay.py
├── notebooks/
│   └── 1.0-khao-sat-ban-dau.ipynb # Khảo sát ban đầu về khuyết tật dữ liệu
├── ket_qua/                       # Sinh ra từ mã (có trong kho GitHub)
│   ├── hinh/                      # Bốn biểu đồ PNG
│   ├── bang/                      # Ba bảng CSV
│   ├── tom_tat.json              # Các số liệu chính
│   └── nhat_ky.log                # Nhật ký lần chạy gần nhất
└── tai_lieu/
    ├── BAO_CAO.pdf
    ├── SLIDE.pdf
    └── tu_dien_du_lieu.md         # Ý nghĩa, đơn vị, miền giá trị từng cột
```

Dữ liệu chảy một chiều: `data/raw/` → `data/interim/` → `data/processed/` → `ket_qua/`. Xóa `interim`, `processed` và `ket_qua` rồi chạy lại một lệnh sẽ tạo lại đầy đủ.

## Danh sach lop

| Tên lớp | Tệp chứa | Trách nhiệm |
| :--- | :--- | :--- |
| `LoiDuLieuSpotify` | `src/spotify_the_loai/lop_co_so.py` | Ngoại lệ gốc của dự án, mọi lỗi nghiệp vụ đều kế thừa từ lớp này. |
| `ThieuCotError` | `src/spotify_the_loai/lop_co_so.py` | Báo bảng dữ liệu thiếu một hoặc nhiều cột bắt buộc. |
| `LoiCauHinhError` | `src/spotify_the_loai/lop_co_so.py` | Báo tệp cấu hình thiếu khóa hoặc có giá trị không hợp lệ. |
| `BoNapNguon` | `src/spotify_the_loai/lop_co_so.py` | Lớp trừu tượng (`abc.ABC`) kiểm tra tệp, đọc CSV, kiểm tra lược đồ cột và đếm số dòng đọc/bị loại; mỗi nguồn dữ liệu cài đè `doc_du_lieu`. |
| `NapTracksCsv` | `src/spotify_the_loai/nap.py` | Lớp con của `BoNapNguon` đọc `tracks.csv`, giữ `id`, `id_artists`, `release_date` ở dạng chuỗi. |
| `NapArtistsCsv` | `src/spotify_the_loai/nap.py` | Lớp con của `BoNapNguon` đọc `artists.csv`, bỏ dòng thiếu mã nghệ sĩ và điền `[]` cho thể loại rỗng. |
| `BoNapDuLieu` | `src/spotify_the_loai/nap.py` | Chọn lớp nạp phù hợp cho một đường dẫn và hợp nhất hai nguồn khi có đủ tệp. |
| `BoHopNhatSpotify` | `src/spotify_the_loai/hop_nhat.py` | Lấy nghệ sĩ đầu tiên của mỗi bài, ghép trái với `artists`, gán nhóm thể loại theo đa số và đếm số bài không khớp khóa. |
| `BoLamSachSpotify` | `src/spotify_the_loai/lam_sach.py` | Trích năm phát hành, ép kiểu số, loại dòng thiếu hoặc trùng, chuẩn hóa nhãn thể loại và thống kê số mục đã xử lý. |
| `PhanTichCoSo` | `src/spotify_the_loai/phan_tich.py` | Lớp trừu tượng (`abc.ABC`) quy định giao diện `thuc_hien` chung cho các phép phân tích trên bảng đã lọc. |
| `BoLocDuLieu` | `src/spotify_the_loai/phan_tich.py` | Lọc bản ghi theo khoảng năm và nhóm thể loại, đồng thời quy đổi thời lượng sang phút. |
| `PhanTichDoPhoBien` | `src/spotify_the_loai/phan_tich.py` | Lớp con của `PhanTichCoSo` tính số bài, trung vị độ phổ biến và trung vị thời lượng theo nhóm thể loại. |
| `PhanTichBienDongThoiLuong` | `src/spotify_the_loai/phan_tich.py` | Lớp con của `PhanTichCoSo` so sánh thời lượng trung vị của từng thể loại giữa hai mốc thời gian. |
| `PhanTichThapKy` | `src/spotify_the_loai/phan_tich.py` | Lớp con của `PhanTichCoSo` tính độ phổ biến và thời lượng trung vị theo từng thập kỷ. |
| `BoPhanTichTheLoai` | `src/spotify_the_loai/phan_tich.py` | Điều phối bộ lọc cùng các phép phân tích và trả về các bảng thống kê và từ điển kết quả. |
| `BoVeBieuDoSpotify` | `src/spotify_the_loai/bieu_do.py` | Nhận kết quả của `BoPhanTichTheLoai` và vẽ bốn biểu đồ PNG vào thư mục đích. |

Quan hệ giữa các lớp:

- **Kế thừa:** `BoNapNguon` có hai lớp con (`NapTracksCsv`, `NapArtistsCsv`); `PhanTichCoSo` có ba lớp con (`PhanTichDoPhoBien`, `PhanTichBienDongThoiLuong`, `PhanTichThapKy`). Mỗi lớp con cài đè một phương thức trừu tượng với cùng giao diện nhưng xử lý khác nhau.
- **Chứa:** `BoVeBieuDoSpotify` nhận một đối tượng `BoPhanTichTheLoai` qua `__init__` và dùng các bảng của nó; `BoPhanTichTheLoai` nhận (hoặc tự tạo) một `BoLocDuLieu` qua `__init__` và dùng các lớp phân tích thành phần; `BoNapDuLieu` dùng các lớp nạp và `BoHopNhatSpotify`.
- **Sáu hàm công khai** (`nap_du_lieu`, `lam_sach`, `thong_ke_lam_sach`, `tong_hop`, `tra_loi_cau_hoi`, `ve_bieu_do`) chỉ tạo đối tượng của lớp tương ứng rồi gọi phương thức.

## Quyet dinh lam sach du lieu

| Khuyết tật gặp phải | Cách xử lý | Lý do chọn cách đó |
| :--- | :--- | :--- |
| **Giá trị thiếu** (`gia_tri_thieu` = 61.099 ô): 71 bài thiếu `name`, 49.168 bài có `genres` rỗng (`[]`), 11.860 bài thiếu `genres` vì không khớp nghệ sĩ; không có ô thiếu ở bốn cột lõi `id`, `release_date`, `popularity`, `duration_ms`. | Không điền khuyết. Dòng thiếu ở cột lõi sẽ bị loại (thực tế không có dòng nào). Bài thiếu thể loại được gán nhãn `Khac` và loại khỏi xếp hạng; `name` không dùng trong phân tích nên giữ nguyên. | Điền trung bình hay trung vị sẽ tạo thể loại hoặc độ phổ biến giả. Xóa hẳn bài thiếu thể loại làm mất dấu vết của 130.595 bài trong 1970–2020; giữ nhãn `Khac` thì vẫn đếm và báo cáo được. |
| **Bản ghi trùng** (`ban_ghi_trung` = 27.251): không có `id` trùng, nhưng 27.251 dòng trùng nội dung (cùng `name`, `artists`, `duration_ms`, khác `id`). | Giữ dòng xuất hiện đầu tiên, loại các dòng sau. | Bản phát hành lại và album tổng hợp làm một bài bị đếm nhiều lần. Nếu giữ nguyên các bản trùng, nhóm thấp nhất có trung vị 25 điểm thay vì 27 và chênh lệch thành 23 điểm thay vì 21. |
| **Sai kiểu và định dạng không đồng nhất** (`kieu_sai` = 138.591 ô): `release_date` là chuỗi với ba định dạng, trong đó 136.489 ô chỉ có năm (`YYYY`) và 2.102 ô dạng `YYYY-MM`; `popularity`, `duration_ms` được kiểm tra ép kiểu số (không có ô hỏng). | Dùng biểu thức chính quy tách năm thành số nguyên `nam_phat_hanh`, kiểm tra ngày lịch có thật; ép `popularity`, `duration_ms` sang số; đọc chuỗi danh sách `id_artists`, `genres` bằng `ast.literal_eval`. | Ép toàn bộ sang ngày đầy đủ sẽ loại 136.489 bài chỉ có năm, phần lớn là bài thập niên 1970. Câu hỏi chỉ cần năm nên trích năm là đủ và không mất dữ liệu. |
| **Danh mục chưa chuẩn hóa** (`danh_muc_chuan_hoa` = 525.644 dòng, tức số bài có danh sách `genres` thô được gom nhóm): 4.514 nhãn thể loại thô khác nhau xuất hiện trong bảng bài hát. | Gom về 6 nhóm và `Khac` theo từ khóa trong `nhom_the_loai`. Từ khóa khớp **theo ranh giới từ**; mỗi nghệ sĩ thuộc nhóm khớp với **nhiều thể loại thô nhất**, hòa thì ưu tiên nhóm khai báo trước. | So khớp chuỗi con và "Pop ưu tiên" (cách cũ) xếp nhầm `dancehall` vào Electronic, `piedmont blues` vào Electronic (chứa "edm"), `barockinterpreten` vào Rock, và đẩy 15.519 bài của nghệ sĩ hip hop có nhãn phụ "pop rap" sang Pop. Với cách cũ, kết quả là 46 / 29 (hai nhóm đồng hạng) / chênh 17 điểm; với cách mới là 48 / 27 / chênh 21 điểm. |
| **Khóa không khớp** khi hợp nhất: 11.860 bài không có nghệ sĩ tương ứng trong `artists.csv`. | Ghép trái để giữ nguyên số dòng, gán nhãn `Khac`, ghi số bài không khớp vào nhật ký (`khong_khop=11860`). | Ghép trong sẽ lặng lẽ làm mất các bài này; ghép trái cho phép đếm và báo cáo chính xác. |

Số dòng bị loại được ghi trong `ket_qua/nhat_ky.log` ở từng giai đoạn, kèm lý do: khi nạp, không dòng nào bị loại; làm sạch loại 27.251 dòng (toàn bộ do trùng nội dung); khi phân tích, từ 559.421 dòng sạch còn 309.660 dòng dùng để xếp hạng (loại 119.166 dòng ngoài 1970–2020 và 130.595 dòng nhãn `Khac`).

## Ket qua chinh

Các con số dưới đây trùng với `ket_qua/tom_tat.json` (`seed = 42`).

**Quy mô dữ liệu:** 586.672 bài hát thô → 559.421 bài sạch → 309.660 bài dùng để xếp hạng (1970–2020, đã bỏ nhãn `Khac`).

**Độ phổ biến trung vị, giai đoạn 1970–2020 (thang 0–100):**

| Nội dung | Kết quả |
| :--- | :--- |
| Nhóm cao nhất (`nhom_pho_bien_nhat`) | **Hip-Hop/Rap**, 48,0 điểm (25.501 bài) |
| Nhóm thấp nhất (`nhom_it_pho_bien_nhat`) | **Electronic/Dance**, 27,0 điểm (11.940 bài) |
| Chênh lệch (`chenh_lech_do_pho_bien`) | **21,0 điểm** |

**Thời lượng trung vị (phút) giữa hai mốc thời gian:**

| Nhóm | 1970–1979 | 2010–2020 | Thay đổi | Số bài 1970–1979 | Số bài 2010–2020 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Hip-Hop/Rap (cao nhất) | 3,882 | 3,467 | **−10,70%** | 20 | 16.678 |
| Electronic/Dance (thấp nhất) | 4,672 | 3,398 | **−27,26%** | 139 | 7.698 |

Nhận xét: cả hai nhóm đều ngắn lại; Electronic/Dance rút ngắn mạnh nhất trong sáu nhóm. Mức thay đổi của Hip-Hop/Rap dựa trên chỉ 20 bài ở thập niên 1970 nên chỉ mang tính tham khảo. Điểm `popularity` của Spotify ưu tiên bài mới, mà 65% số bài Hip-Hop/Rap thuộc 2010–2020, nên thứ hạng độ phổ biến phản ánh một phần cơ cấu thời gian của từng nhóm (xem giới hạn trong `tai_lieu/BAO_CAO.pdf`).

## Moi truong

- **Yêu cầu:** Python 3.12 trở lên (NumPy 2.5 không hỗ trợ Python 3.11).
- **Đã chạy thử:** Python 3.12.10 (môi trường `.venv` chạy notebook và kiểm thử) và Python 3.14.7 trên Windows 10 / Windows 11 (64-bit, PowerShell), cùng Python 3.13 trên Ubuntu Linux.
- **Thư viện:** `requirements.txt` sinh bằng `pip freeze` trong môi trường ảo của dự án, ghim chính xác mọi gói (kể cả gói phụ thuộc); các thư viện dùng trực tiếp là `pandas==3.1.1`, `numpy==2.5.5`, `matplotlib==3.11.2`, `PyYAML==6.0.4`, `pytest==9.2.0` và `ipykernel==7.4.0` (phục vụ chạy notebook).
- **Tài nguyên:** chạy toàn bộ không cần mạng, hoàn thành trong dưới 5 phút, cần khoảng 2 GB RAM trống.
