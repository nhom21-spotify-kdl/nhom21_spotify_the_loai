# Phan tich do pho bien va bien dong thoi luong cac nhom the loai am nhac tren Spotify (1970-2020)

## Cau hoi phan tich

> Trong giai đoạn **1970–2020**, nhóm thể loại âm nhạc nào đạt điểm phổ biến trung vị cao nhất, chênh lệch bao nhiêu điểm so với nhóm thấp nhất, và thời lượng trung vị (phút) của hai nhóm này thay đổi bao nhiêu phần trăm giữa thập niên 1970 (**1970–1979**) với giai đoạn **2010–2020**?

**Lý do chọn đại lượng trung vị (median):**
- Chỉ số độ phổ biến (`popularity`, thang `0–100` điểm) có phân phối lệch phải mạnh do lượng lớn bản thu lưu trữ ít lượt nghe (`0` điểm).
- Thời lượng bài hát (`duration_ms`, quy đổi sang phút) chứa nhiều giá trị ngoại lai rất lớn (bản giao hưởng, opera, DJ set dài từ 30 đến hơn 90 phút).
- Dùng **trung vị** giúp phản ánh đúng bài hát điển hình của từng nhóm thể loại mà không bị kéo lệch bởi các giá trị cực trị như trung bình cộng.

## Nguon du lieu

Dự án hợp nhất hai nguồn dữ liệu độc lập theo khóa định danh nghệ sĩ từ bộ dữ liệu công khai **Spotify Dataset 1921-2020, 600k+ Tracks** (thu thập qua Spotify Web API):
- **Đường dẫn bộ dữ liệu gốc:** https://www.kaggle.com/datasets/yamaerenay/spotify-dataset-19212020-600k-tracks
- **Giấy phép sử dụng:** **Community Data License Agreement - Sharing - Version 1.0 (`CDLA-Sharing-1.0`)** — cho phép tải về, xử lý, phân tích và chia sẻ lại cho mục đích học tập, nghiên cứu phi thương mại kèm ghi nhận nguồn dữ liệu từ Spotify / Kaggle.

Hai tệp dữ liệu thô đặt trong `data/raw/` (chỉ đọc, không chỉnh sửa):
1. `data/raw/tracks.csv` (**586.672 dòng, 20 cột**, dung lượng ~116 MB): thông tin từng bài hát gồm định danh `id`, tên bài `name`, ngày phát hành `release_date`, danh sách mã nghệ sĩ `id_artists`, điểm phổ biến `popularity` (thang `0–100`) và thời lượng `duration_ms` (mili-giây).
2. `data/raw/artists.csv` (**1.162.095 dòng, 5 cột**, dung lượng ~68 MB): thông tin từng nghệ sĩ gồm định danh `id`, tên nghệ sĩ `name`, số người theo dõi `followers`, điểm phổ biến nghệ sĩ `popularity` và danh sách thể loại `genres`.

## Cach chay

Thực hiện tuần tự các lệnh dưới đây từ thư mục gốc của kho mã (không cần kết nối mạng sau khi đã cài thư viện và đặt tệp dữ liệu thô):

```powershell
# 1. Tao va kich hoat moi truong ao (Windows PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# (Tren Linux / macOS dung: source .venv/bin/activate)

# 2. Cai dat dung phien ban thu vien phu thuoc
pip install -r requirements.txt

# 3. Tai tracks.csv va artists.csv tu trang Kaggle o muc Nguon du lieu
#    va dat vao thu muc data/raw/ (giu nguyen ten tep):
#    - data/raw/tracks.csv
#    - data/raw/artists.csv

# 4. Chay toan bo quy trinh (nap -> lam sach -> phan tich -> ve bieu do)
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml

# Co the chay tung giai doan rieng le:
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do

# 5. Chay kiem thu don vi (khong can mang, khong can tep trong data/)
pytest -q
```

## Cau truc thu muc

```text
nhom21_spotify_the_loai/
|-- README.md                       # Ban mo ta du an theo 8 muc bat buoc
|-- PHAN_CONG.md                    # Bang phan cong va so commit tung thanh vien
|-- requirements.txt                # Cac thu vien phu thuoc ghim phien ban chinh xac
|-- cau_hinh.yaml                   # Toan bo duong dan, tham so loc va quy tac nhom the loai
|-- chay.py                         # Diem vao duy nhat cua chuong trinh (CLI argparse)
|-- .gitignore                      # Loai data/, .venv/, __pycache__/, ket_qua/
|-- data/
|   |-- raw/                        # Du lieu goc tracks.csv va artists.csv (CHI DOC)
|   |-- external/                   # Bang tra cuu ngoai (neu co)
|   |-- interim/                    # Du lieu trung gian sau hop nhat, sinh tu ma
|   `-- processed/                  # Du lieu sach dung cho phan tich, sinh tu ma
|-- src/
|   `-- spotify_the_loai/
|       |-- __init__.py             # Xuat 6 ham cong khai bat buoc
|       |-- cau_hinh.py             # Doc va kiem tra tinh hop le cua cau_hinh.yaml
|       |-- lop_co_so.py            # Lop ngoai le rieng va lop truu tuong BoNapNguon
|       |-- nap.py                  # Cac lop con nap tracks.csv, artists.csv
|       |-- lam_sach.py             # Lop hop nhat va lam sach du lieu Spotify
|       |-- phan_tich.py            # Lop tong hop thong ke va tra loi cau hoi phan tich
|       `-- bieu_do.py              # Lop va ham ve bieu do xuat PNG >= 150 dpi
|-- tests/
|   |-- du_lieu_mau/                # Du lieu mau nho (< 100 KB) phuc vu kiem thu
|   |-- test_nap.py
|   |-- test_lam_sach.py
|   |-- test_phan_tich.py
|   `-- test_bieu_do.py
|-- notebooks/
|   `-- 1.0-khao-sat-ban-dau.ipynb  # Notebook khao sat du lieu tho ban dau
|-- ket_qua/
|   |-- hinh/                       # Cac bieu do ket qua dinh dang .png
|   |-- bang/                       # Cac bang thong ke tong hop dinh dang .csv
|   |-- tom_tat.json                # So lieu tong hop chinh ma hoa UTF-8
|   `-- nhat_ky.log                 # Nhat ky thoi gian va so dong tung giai doan
`-- tai_lieu/
    |-- BAO_CAO.pdf
    |-- SLIDE.pdf
    `-- tu_dien_du_lieu.md          # Y nghia, don vi va mien gia tri tung cot
```

## Danh sach lop

| Tên lớp | Tệp chứa | Trách nhiệm trong một câu |
| :--- | :--- | :--- |
| `LoiDuLieuSpotify` | `src/spotify_the_loai/lop_co_so.py` | Lớp ngoại lệ gốc của dự án cho mọi lỗi dữ liệu và nghiệp vụ. |
| `ThieuCotError` | `src/spotify_the_loai/lop_co_so.py` | Biểu diễn lỗi khi bảng dữ liệu thiếu một hoặc nhiều cột bắt buộc. |
| `LoiCauHinhError` | `src/spotify_the_loai/lop_co_so.py` | Biểu diễn lỗi khi tệp cấu hình YAML thiếu khóa hoặc mang giá trị không hợp lệ. |
| `BoNapNguon` | `src/spotify_the_loai/lop_co_so.py` | Lớp cơ sở trừu tượng định nghĩa giao diện kiểm tra tệp, kiểm tra lược đồ cột và đọc dữ liệu thô. |
| `NapTracksCsv` | `src/spotify_the_loai/nap.py` | Nạp tệp `tracks.csv` và đối chiếu danh sách cột bắt buộc của bảng bài hát. |
| `NapArtistsCsv` | `src/spotify_the_loai/nap.py` | Nạp tệp `artists.csv` và đối chiếu danh sách cột bắt buộc của bảng nghệ sĩ. |
| `BoHopNhatSpotify` | `src/spotify_the_loai/lam_sach.py` | Tách nghệ sĩ chính đầu tiên, ghép bảng bài hát với nghệ sĩ và ánh xạ nhóm thể loại chính. |
| `BoLamSachSpotify` | `src/spotify_the_loai/lam_sach.py` | Xử lý giá trị thiếu, bản ghi trùng, chuẩn hóa kiểu ngày/số và thống kê số lượng khuyết tật đã làm sạch. |
| `BoPhanTichTheLoai` | `src/spotify_the_loai/phan_tich.py` | Tính thống kê trung vị độ phổ biến và biến động thời lượng giữa hai giai đoạn để trả lời câu hỏi nghiên cứu. |
| `BoVeBieuDoSpotify` | `src/spotify_the_loai/bieu_do.py` | Dựng và xuất các biểu đồ trực quan hóa kết quả phân tích ra tệp PNG độ phân giải 150 dpi. |

## Quyet dinh lam sach du lieu

| Khuyết tật gặp phải | Cách xử lý | Lý do chọn cách đó |
| :--- | :--- | :--- |
| **Giá trị thiếu (`gia_tri_thieu`)**: thiếu tên bài hát (`name`: 71 dòng trong `tracks.csv`), thiếu tên nghệ sĩ (`name`: 3 dòng) hoặc `followers` (11 dòng trong `artists.csv`), hoặc thiếu giá trị ở các cột phân tích chính (`popularity`, `duration_ms`, `release_date`). | Loại bỏ các dòng thiếu ở những cột định danh/phân tích bắt buộc (`id`, `name`, `release_date`, `popularity`, `duration_ms`); điền `0` cho `followers` bị thiếu ở thông tin phụ của nghệ sĩ; ghi nhận số lượng vào nhật ký. | Tỷ lệ dòng thiếu tên bài hát rất nhỏ (`71 / 586.672 ≈ 0,012%`), loại bỏ không làm lệch phân phối; ngược lại nếu điền tên giả hoặc điền trung bình cho `popularity`/`duration_ms` sẽ tạo ra điểm số nhân tạo làm sai lệch trung vị thể loại. |
| **Bản ghi trùng lặp (`ban_ghi_trung`)**: trùng toàn dòng hoặc trùng khóa định danh `id` bài hát / `id` nghệ sĩ khi ghép bảng. | Khử trùng theo khóa `id` (`keep="first"`) trên cả bảng bài hát và bảng nghệ sĩ trước khi `left merge`. | Mỗi mã Spotify `id` đại diện duy nhất cho một bài hát hoặc nghệ sĩ; nếu không khử trùng `artists.id` trước khi ghép thì một bài hát sẽ bị nhân bản thành nhiều dòng, làm phình sai cỡ mẫu của thể loại đó. |
| **Kiểu dữ liệu & định dạng chưa đồng nhất (`kieu_sai`)**: `release_date` lưu lẫn cả định dạng đầy đủ `YYYY-MM-DD`, `YYYY-MM` và chỉ có năm `YYYY`; `id_artists` và `genres` lưu dưới dạng chuỗi biểu diễn danh sách (`"['id1', 'id2']"`); có thể xuất hiện thời lượng `duration_ms <= 0` hoặc `popularity` ngoài `[0, 100]`. | Trích xuất 4 ký tự năm đầu tiên và ép kiểu số nguyên thành `nam_phat_hanh` (`errors="coerce"`); phân tích cú pháp an toàn chuỗi danh sách bằng `ast.literal_eval`; lọc bỏ bản ghi có năm không hợp lệ, `duration_ms <= 0` hoặc `popularity` ngoài `[0, 100]`. | Phân tích theo giai đoạn `1970–2020` chỉ cần độ chính xác cấp năm — nếu ép chuẩn `YYYY-MM-DD` cứng nhắc sẽ làm mất toàn bộ các bài hát lịch sử chỉ ghi năm `YYYY` (đặc biệt nhiều ở thập niên 1970), gây thiên lệch nghiêm trọng về phía nhạc hiện đại. |
| **Danh mục thể loại phân mảnh & khóa nghệ sĩ mồ côi (`danh_muc_chuan_hoa`)**: hàng nghìn nhãn thể loại con chi tiết (`dance pop`, `alt rock`, ...), nghệ sĩ có `genres` rỗng `[]`, và **11.860 bài hát** (`~2,02%`) có mã nghệ sĩ chính không tồn tại trong `artists.csv`. | Lấy nghệ sĩ chính đầu tiên (`nghe_si_dau_tien`), chuẩn hóa chữ thường và gom về **6 nhóm thể loại lớn** theo từ khóa trong `cau_hinh.yaml`; các bài có `genres` rỗng, không khớp từ khóa hoặc không khớp khóa nghệ sĩ được gán nhãn `"Khac"` (ghi nhật ký số dòng không khớp) và tách riêng khi xếp hạng 6 nhóm chính. | Giữ lại `"Khac"` trong bảng sạch giúp bảo toàn quy mô dữ liệu và minh bạch tỷ lệ thiếu nhãn, đồng thời tách `"Khac"` khỏi bảng xếp hạng 6 thể loại để tránh so sánh khập khiễng một nhóm gom tạp với các thể loại âm nhạc xác định. |

## Ket qua chinh

Các con số tổng hợp giai đoạn **1970–2020** trên 6 nhóm thể loại âm nhạc xác định (đối chiếu với `ket_qua/tom_tat.json`):

- **Nhóm thể loại có độ phổ biến trung vị cao nhất:** **`Hip-Hop/Rap`** với **`46,0` điểm** (`19.333` bài hát).
- **Nhóm thể loại có độ phổ biến trung vị thấp nhất:** **`Electronic/Dance`** với **`27,0` điểm** (`8.179` bài hát; xếp ngay dưới `Classical/Soundtrack` ở mức `28,0` điểm, còn `Pop` và `Rock` cùng đạt `33,0` điểm, `Jazz/Blues` đạt `31,0` điểm).
- **Chênh lệch độ phổ biến trung vị (cao nhất so với thấp nhất):** **`19,0` điểm** (`46,0 - 27,0`).
- **Biến động thời lượng trung vị giữa thập niên `1970–1979` và giai đoạn `2010–2020`:**
  - **`Hip-Hop/Rap` (nhóm phổ biến nhất):** giảm từ **`4,02` phút** (`1970–1979`) xuống **`3,46` phút** (`2010–2020`), tương ứng mức thay đổi **`-13,99%`** (ngắn đi khoảng `34 giây`).
  - **`Electronic/Dance` (nhóm thấp nhất):** giảm nhẹ từ **`3,76` phút** (`1970–1979`) xuống **`3,65` phút** (`2010–2020`), tương ứng mức thay đổi **`-2,94%`** (ngắn đi khoảng `7 giây`).

**Diễn giải ý nghĩa thực tế và giới hạn của số liệu:**
1. **Hiệu ứng thời điểm đo của chỉ số `popularity`:** Trên Spotify, `popularity` phản ánh mức độ nghe gần đây trên nền tảng streaming chứ không phải doanh số bán đĩa lúc bài hát ra mắt. `Hip-Hop/Rap` dẫn đầu trung vị (`46,0` điểm) vì phần lớn danh mục của thể loại này phát hành trong kỷ nguyên streaming (sau 2010) và đang được nghe tích cực, trong khi `Pop` (`207.742` bài) và `Rock` (`77.107` bài) có kho bài hát cũ khổng lồ từ thập niên 1970–1990 ít lượt nghe lại hơn nên kéo trung vị chung xuống `33,0` điểm.
2. **Xu hướng rút ngắn thời lượng trong kỷ nguyên streaming:** Mức giảm gần **`14%`** của `Hip-Hop/Rap` phản ánh sự dịch chuyển từ các bản old-school rap pha funk/disco dài trên 4 phút ở thập niên 1970 sang cấu trúc bài hát ngắn gọn (~`3,0–3,5` phút) trong giai đoạn `2010–2020`, phù hợp với hành vi nghe trên thiết bị di động và cơ chế tính lượt phát (stream) sau 30 giây của Spotify. Ngược lại, `Electronic/Dance` giữ thời lượng bản chuẩn (radio edit ~`3,6–3,8` phút) tương đối ổn định (`-2,94%`).
3. **Giới hạn kết luận:** Số lượng bài hát `Hip-Hop/Rap` ở thập niên sơ khai `1970–1979` còn ít hơn nhiều so với `2010–2020`, và quy tắc lấy nghệ sĩ đầu tiên bỏ qua đóng góp thể loại của nghệ sĩ hát cùng (featuring). Ngoài ra, một lượng đáng kể nghệ sĩ độc lập trên Spotify để trống trường `genres` (`[]`), nên kết quả chỉ đại diện cho tập bài hát của các nghệ sĩ đã được gắn nhãn thể loại.

## Moi truong

- **Phiên bản Python đã kiểm thử:** `Python 3.12.10` (64-bit)
- **Hệ điều hành đã chạy thử:** `Windows 10 / Windows 11 (x86_64)`
- **Hạt giống ngẫu nhiên cố định (`seed`):** `42` (cấu hình trong `cau_hinh.yaml`)
- **Các thư viện phụ thuộc chính (`requirements.txt`):**
  - `pandas==3.1.1`
  - `numpy==2.5.5`
  - `matplotlib==3.11.2`
  - `PyYAML==6.0.4`
  - `pytest==9.2.0`
