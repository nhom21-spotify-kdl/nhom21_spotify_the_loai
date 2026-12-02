## 3. Dữ liệu đầu ra của mô-đun phân tích và CLI (`tv3`)

### 3.1. Bảng thống kê theo nhóm thể loại (`ket_qua/bang/thong_ke_the_loai.csv`)
| Tên cột | Kiểu dữ liệu | Đơn vị | Mô tả |
| :--- | :--- | :--- | :--- |
| `the_loai_chinh` | `str` | — | Tên nhóm thể loại chính được quy đổi từ danh sách `genres` của nghệ sĩ |
| `so_bai_hat` | `int` | bài | Tổng số bài hát hợp lệ thuộc nhóm thể loại trong giai đoạn 1970–2020 |
| `trung_vi_do_pho_bien` | `float` | điểm (0–100) | Giá trị trung vị của chỉ số `popularity` của nhóm thể loại |
| `trung_vi_thoi_luong_phut` | `float` | phút | Giá trị trung vị của thời lượng bài hát sau khi quy đổi từ `duration_ms / 60000` |

### 3.2. Bảng biến động thời lượng giữa hai mốc giai đoạn (`ket_qua/bang/bien_dong_thoi_luong.csv`)
| Tên cột | Kiểu dữ liệu | Đơn vị | Mô tả |
| :--- | :--- | :--- | :--- |
| `the_loai_chinh` | `str` | — | Tên nhóm thể loại chính xuất hiện ở cả hai giai đoạn so sánh |
| `thoi_luong_1970_1979` | `float` | phút | Thời lượng trung vị của nhóm thể loại trong thập niên 1970 (1970–1979) |
| `thoi_luong_2010_2020` | `float` | phút | Thời lượng trung vị của nhóm thể loại trong giai đoạn 2010–2020 |
| `phan_tram_thay_doi` | `float` | `%` | Tỷ lệ phần trăm thay đổi thời lượng trung vị từ 1970–1979 sang 2010–2020 |

### 3.3. Tệp tóm tắt kết quả (`ket_qua/tom_tat.json`)
Tệp JSON mã hóa UTF-8 lưu các chỉ số tổng hợp phục vụ báo cáo và biểu đồ:
- `nhom_pho_bien_nhat`, `diem_trung_vi_cao_nhat`: nhóm thể loại có trung vị độ phổ biến cao nhất và điểm tương ứng.
- `nhom_it_pho_bien_nhat`, `diem_trung_vi_thap_nhat`: nhóm thể loại có trung vị độ phổ biến thấp nhất và điểm tương ứng.
- `chenh_lech_do_pho_bien`: hiệu số giữa điểm trung vị cao nhất và thấp nhất.
- `thong_ke_khop_nghe_si`: số lượng bài hát khớp và không khớp nghệ sĩ chính.
- `bang_the_loai`, `bang_bien_dong`: danh sách bản ghi chi tiết của hai bảng thống kê trên.