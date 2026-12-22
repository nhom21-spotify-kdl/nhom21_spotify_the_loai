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

## 3. Bảng sạch `data/processed/spotify_sach.csv` (559.421 dòng × 27 cột)

Gồm 20 cột của `tracks.csv` (ý nghĩa như mục 1; `popularity`, `duration_ms` đã ép kiểu số) và 7 cột thêm vào khi hợp nhất, làm sạch:

| Tên cột | Kiểu | Đơn vị | Miền giá trị | Ý nghĩa |
| :--- | :--- | :--- | :--- | :--- |
| `id_nghe_si_chinh` | Chuỗi | — | Mã 22 ký tự hoặc trống | Nghệ sĩ đầu tiên tách từ `id_artists`, dùng làm khóa ghép |
| `genres` | Chuỗi | — | Chuỗi danh sách Python, `'[]'` hoặc trống (11.860 bài không khớp nghệ sĩ) | Danh sách thể loại thô của nghệ sĩ chính |
| `the_loai_chinh` | Chuỗi | — | `Pop`, `Rock`, `Hip-Hop/Rap`, `Electronic/Dance`, `Jazz/Blues`, `Classical/Soundtrack`, `Khac` | Nhóm thể loại chuẩn hóa theo từ khóa trong `cau_hinh.yaml` (khớp theo ranh giới từ, chọn nhóm đa số) |
| `ten_nghe_si` | Chuỗi | — | Văn bản tự do hoặc trống | Tên nghệ sĩ chính (cột `name` của `artists.csv`) |
| `do_pho_bien_nghe_si` | Số thực | Điểm | `[0, 100]` hoặc trống | Điểm phổ biến của nghệ sĩ chính (cột `popularity` của `artists.csv`) |
| `luot_theo_doi_nghe_si` | Số thực | Người | `>= 0` hoặc trống | Số người theo dõi nghệ sĩ chính (cột `followers` của `artists.csv`) |
| `nam_phat_hanh` | Số nguyên (`int64`) | Năm | `[1900, 2021]` trong bảng sạch; `[1970, 2020]` sau khi lọc để phân tích | Năm phát hành trích từ `release_date` |

Bảng trung gian `data/interim/tracks_artists_merged.csv` (586.672 dòng × 26 cột) có các cột như trên trừ `nam_phat_hanh`, và chưa loại bản ghi trùng.

## 4. Cột dẫn xuất khi phân tích và trong bảng kết quả `ket_qua/bang/`

| Tên cột | Có trong | Kiểu | Đơn vị | Miền giá trị | Ý nghĩa |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `thoi_luong_phut` | bảng đã lọc (trong bộ nhớ) | Số thực | Phút | `> 0` | `duration_ms / 60 000` |
| `the_loai_chinh` | b1, b2, b3 | Chuỗi | — | 6 nhóm (đã bỏ `Khac`) | Nhóm thể loại |
| `so_bai_hat` | b1, b3 | Số nguyên | Bài | `>= 1` | Số bài hát trong nhóm |
| `trung_vi_do_pho_bien` | b1, b3 | Số thực | Điểm | `[0, 100]` | Trung vị `popularity` của nhóm |
| `trung_vi_thoi_luong_phut` | b1, b3 | Số thực | Phút | `> 0` | Trung vị thời lượng của nhóm |
| `trung_vi_moc_dau` | b2 | Số thực | Phút | `> 0` | Thời lượng trung vị ở mốc 1970–1979 |
| `trung_vi_moc_cuoi` | b2 | Số thực | Phút | `> 0` | Thời lượng trung vị ở mốc 2010–2020 |
| `phan_tram_thay_doi` | b2 | Số thực | % | Số thực bất kỳ (âm là ngắn lại) | `(mốc cuối − mốc đầu) / mốc đầu × 100` |
| `thap_ky` | b3 | Số nguyên | Năm | `{1970, 1980, …, 2020}` | `(nam_phat_hanh // 10) × 10`; thập kỷ 2020 chỉ có năm 2020 |
| `moc` | bảng vẽ h3 (trong bộ nhớ) | Chuỗi | — | `1970-1979`, `2010-2020` | Nhãn mốc thời gian của từng bài |
