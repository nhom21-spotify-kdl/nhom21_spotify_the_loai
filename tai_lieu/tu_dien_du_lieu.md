# Từ điển dữ liệu

## 1. Bảng thô `data/raw/tracks.csv` (586.672 dòng × 20 cột)

| Tên cột | Kiểu gốc | Đơn vị | Miền giá trị / Định dạng | Ý nghĩa |
| :--- | :--- | :--- | :--- | :--- |
| `id` | Chuỗi | — | Chuỗi 22 ký tự duy nhất | Mã định danh Spotify của bài hát |
| `name` | Chuỗi | — | Văn bản tự do (71 giá trị thiếu) | Tên bài hát |
| `popularity` | Số nguyên | Điểm | `[0, 100]` | Điểm phổ biến của bài hát trên Spotify |
| `duration_ms` | Số nguyên | Mili giây (ms) | `> 0` | Thời lượng bài hát tính bằng mili giây |
| `explicit` | Số nguyên | Nhị phân | `{0, 1}` | Đánh dấu bài hát có ca từ nhạy cảm |
| `artists` | Chuỗi | — | Chuỗi danh sách Python `['...']` | Tên các nghệ sĩ thể hiện bài hát |
| `id_artists` | Chuỗi | — | Chuỗi danh sách Python `['...']` | Mã định danh Spotify của các nghệ sĩ (khóa ghép) |
| `release_date` | Chuỗi | Ngày | `YYYY`, `YYYY-MM`, `YYYY-MM-DD` (1900–2021) | Ngày/năm phát hành bài hát |
| `danceability` | Số thực | Tỷ lệ | `[0.0, 1.0]` | Mức độ phù hợp để nhảy |
| `energy` | Số thực | Tỷ lệ | `[0.0, 1.0]` | Mức độ sôi động, cường độ âm thanh |
| `key` | Số nguyên | Cao độ | `[-1, 11]` | Khóa âm nhạc (Pitch Class) |
| `loudness` | Số thực | dB | Khoảng `[-60, 0]` | Độ lớn âm lượng trung bình |
| `mode` | Số nguyên | Nhị phân | `{0, 1}` | Điệu thứ (`0`) hoặc điệu trưởng (`1`) |
| `speechiness` | Số thực | Tỷ lệ | `[0.0, 1.0]` | Tỷ lệ lời nói trong bản thu |
| `acousticness` | Số thực | Tỷ lệ | `[0.0, 1.0]` | Mức độ nhạc cụ mộc (acoustic) |
| `instrumentalness` | Số thực | Tỷ lệ | `[0.0, 1.0]` | Xác suất bản nhạc không lời |
| `liveness` | Số thực | Tỷ lệ | `[0.0, 1.0]` | Xác suất thu âm trực tiếp có khán giả |
| `valence` | Số thực | Tỷ lệ | `[0.0, 1.0]` | Sắc thái tích cực/vui tươi |
| `tempo` | Số thực | BPM | `>= 0` | Nhịp độ bài hát (nhịp/phút) |
| `time_signature` | Số nguyên | Nhịp | `{0, 1, 3, 4, 5}` | Số phách trong một ô nhịp |

## 2. Bảng thô `data/raw/artists.csv` (1.162.095 dòng × 5 cột)

| Tên cột | Kiểu gốc | Đơn vị | Miền giá trị / Định dạng | Ý nghĩa |
| :--- | :--- | :--- | :--- | :--- |
| `id` | Chuỗi | — | Chuỗi 22 ký tự duy nhất | Mã định danh Spotify của nghệ sĩ (khóa ghép) |
| `followers` | Số thực | Người | `>= 0` (11 giá trị thiếu) | Số lượt người theo dõi nghệ sĩ |
| `genres` | Chuỗi | — | Chuỗi danh sách Python (856.500 dòng `'[]'`) | Danh sách thể loại âm nhạc của nghệ sĩ |
| `name` | Chuỗi | — | Văn bản tự do (3 giá trị thiếu) | Tên nghệ sĩ |
| `popularity` | Số nguyên | Điểm | `[0, 100]` | Điểm phổ biến của nghệ sĩ |

## 3. Các cột dẫn xuất trong bảng sạch & phân tích

| Tên cột | Kiểu | Đơn vị | Miền giá trị | Ý nghĩa |
| :--- | :--- | :--- | :--- | :--- |
| `id_nghe_si_chinh` | Chuỗi | — | Mã nghệ sĩ hoặc `NaN` | Nghệ sĩ đầu tiên tách từ `id_artists` |
| `the_loai_chinh` | Chuỗi | — | 6 nhóm thể loại + `Khac` | Nhóm thể loại chuẩn hóa theo từ khóa trong `cau_hinh.yaml` |
| `nam_phat_hanh` | Số nguyên (`int64`) | Năm | `[1970, 2020]` khi lọc | Năm phát hành trích từ `release_date` |
| `thoi_luong_phut` | Số thực (`float64`) | Phút | `> 0` | Thời lượng bài hát (`duration_ms / 60_000`) |
| `thap_ky` | Số nguyên (`int64`) | Năm | `{1970, 1980, 1990, 2000, 2010, 2020}` | Nhóm thập kỷ (`(nam // 10) * 10`; lưu ý `2020` chỉ có 1 năm) |