## 3. Dữ liệu đầu ra của mô-đun phân tích và CLI (`tv3`)

### 3.1. Bảng phổ biến và thời lượng theo nhóm thể loại (`ket_qua/bang/b1_pho_bien_theo_the_loai.csv`)
| Tên cột | Kiểu dữ liệu | Đơn vị | Miền giá trị | Mô tả |
| :--- | :--- | :--- | :--- | :--- |
| `the_loai_chinh` | `str` | — | Các nhóm thể loại hợp lệ trong `cau_hinh.yaml` (trừ nhóm loại trừ khi xếp hạng) | Tên nhóm thể loại chính được quy đổi từ danh sách `genres` của nghệ sĩ |
| `so_bai_hat` | `int` | bài | $\ge 1$ | Tổng số bài hát hợp lệ thuộc nhóm thể loại trong giai đoạn phân tích |
| `trung_vi_do_pho_bien` | `float` | điểm | $[0, 100]$ | Giá trị trung vị của chỉ số `popularity` của nhóm thể loại |
| `trung_vi_thoi_luong_phut` | `float` | phút | $> 0$ | Giá trị trung vị của thời lượng bài hát sau khi quy đổi từ `duration_ms / 60000` |

### 3.2. Bảng biến động thời lượng giữa hai mốc giai đoạn (`ket_qua/bang/b2_bien_dong_thoi_luong.csv`)
| Tên cột | Kiểu dữ liệu | Đơn vị | Miền giá trị | Mô tả |
| :--- | :--- | :--- | :--- | :--- |
| `the_loai_chinh` | `str` | — | Các nhóm thể loại xuất hiện ở cả hai mốc | Tên nhóm thể loại chính xuất hiện ở cả hai giai đoạn so sánh |
| `trung_vi_moc_dau` | `float` | phút | $> 0$ | Thời lượng trung vị của nhóm thể loại tại mốc quá khứ (`moc_qua_khu`) |
| `trung_vi_moc_cuoi` | `float` | phút | $> 0$ | Thời lượng trung vị của nhóm thể loại tại mốc hiện tại (`moc_hien_tai`) |
| `phan_tram_thay_doi` | `float` | `%` | $(-\infty, +\infty)$ | Tỷ lệ phần trăm thay đổi thời lượng trung vị từ mốc quá khứ sang mốc hiện tại |

### 3.3. Bảng xu hướng theo thập kỷ (`ket_qua/bang/b3_thoi_luong_theo_thap_ky.csv`)
| Tên cột | Kiểu dữ liệu | Đơn vị | Miền giá trị | Mô tả |
| :--- | :--- | :--- | :--- | :--- |
| `thap_ky` | `int` | năm | $\{1970, 1980, 1990, 2000, 2010, 2020\}$ | Mốc năm đầu thập kỷ tính bằng `(nam_phat_hanh // 10) * 10` |
| `the_loai_chinh` | `str` | — | Các nhóm thể loại có trong bảng xếp hạng | Tên nhóm thể loại chính được theo dõi biến động theo thập kỷ |
| `so_bai_hat` | `int` | bài | $\ge 1$ | Tổng số bài hát hợp lệ của nhóm thể loại trong thập kỷ tương ứng |
| `trung_vi_do_pho_bien` | `float` | điểm | $[0, 100]$ | Giá trị trung vị của chỉ số `popularity` của nhóm thể loại trong thập kỷ tương ứng |
| `trung_vi_thoi_luong_phut` | `float` | phút | $> 0$ | Thời lượng trung vị của nhóm thể loại trong từng thập kỷ tương ứng |

### 3.4. Tệp tóm tắt kết quả (`ket_qua/tom_tat.json`)
Tệp JSON mã hóa UTF-8 lưu toàn bộ thông tin tái lập và kết quả tổng hợp với đúng 13 khóa ở cấp ngoài cùng:
- `nhom`, `thanh_vien`, `cau_hoi`, `seed`: thông tin định danh dự án và hạt giống ngẫu nhiên đọc từ mục `du_an` trong `cau_hinh.yaml`.
- `nguon_du_lieu`: danh sách các tệp dữ liệu thô đầu vào (`ten`, `loai`, `duong_dan`).
- `so_dong_tho`, `so_dong_sach`: số lượng bản ghi trước và sau bước hợp nhất – làm sạch.
- `thong_ke_lam_sach`: từ điển 4 chỉ số nguyên kiểm soát làm sạch (`gia_tri_thieu`, `ban_ghi_trung`, `kieu_sai`, `danh_muc_chuan_hoa`).
- `ket_qua`: từ điển các chỉ số trả lời câu hỏi nghiên cứu gồm `nhom_pho_bien_nhat`, `diem_trung_vi_cao_nhat`, `nhom_it_pho_bien_nhat`, `diem_trung_vi_thap_nhat`, `chenh_lech_do_pho_bien`, cùng 3 chỉ số biến động thời lượng (`trung_vi_moc_dau`, `trung_vi_moc_cuoi`, `phan_tram_thay_doi`) cho từng nhóm cao nhất và thấp nhất.
- `hinh`, `bang`: danh sách đường dẫn tương đối tới 3 biểu đồ `.png` (`h1`, `h2`, `h3`) và 3 bảng `.csv` (`b1`, `b2`, `b3`) đã xuất.
- `phien_ban_python`, `thoi_gian_chay_giay`: phiên bản trình thông dịch Python và tổng thời gian thực thi quy trình (tính bằng giây).