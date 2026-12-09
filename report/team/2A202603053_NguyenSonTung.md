# Báo cáo cá nhân · Day 23

- MSSV: 2A202603053
- Họ và tên: Nguyễn Sơn Tùng
- Tên nhóm: N009

## Phần việc và bằng chứng

Phụ trách việc 3 — kiểm OMS: đối chiếu cờ OMS với ảnh gốc, kiểm tra annotation và thuộc tính liên quan, rồi ghi lại mã ảnh, annotation ID, bằng chứng và hướng xử lý trong `ket-qua/issue_list.csv`.

Report máy quét hiện có 9 cờ OMS mức cao; các cờ này đã được đối chiếu và ghi nhận trong issue list:

| Issue | Image ID / annotation | Kết quả đối chiếu |
| --- | --- | --- |
| I-001 | 3 (`oms_0003.jpg`), ann=15;18 | Hai người lớn ở hai ghế khác nhau; ann18 ở S4 nhưng thuộc tính đang ghi S5. Cờ `trung_ghe`; cần sửa seat của ann18 thành S4 sau khi đối chiếu vùng ghế và mask dây S4. |
| I-002 | 9 (`oms_0009.jpg`), ann=51 | Đã xác nhận ann51 là người lớn ở ghế S1, seat đúng; sửa `age=adult` và tắt `can_review`. Cờ `tre_ghe_lai`. |
| I-003 | 12 (`oms_0012.jpg`), ann=85 | Person ở S2 thiếu thuộc tính `belt`, trong khi ann86/87 có mask dây chéo và dây ngang. Cờ `thieu_thuoc_tinh`; bổ sung `belt=fastened` theo mask đang nhìn thấy. |
| I-004 | 17 (`oms_0017.jpg`), ann=117 | Dây chéo nhìn thấy khoảng x=219–366, y=509–706 nhưng chỉ có mask dây ngang ann118. Cờ `thieu_mat_na`; tạo mask seatbelt `part=diagonal`. |
| I-005 | 23 (`oms_0023.jpg`), ann=160 | Cặp vai: point6=(219.1,512.9), point7=(391.1,515.0); L nằm bên phải R. Cờ `pose_dao_lr`; đổi nhãn vai 6↔7 và các khớp cùng tay. |
| I-006 | 23 (`oms_0023.jpg`), ann=160 | Cặp hông: point12=(247.9,697.1), point13=(359.5,701.0); L nằm bên phải R. Cờ `pose_dao_lr`; đổi nhãn hông 12↔13 và các khớp cùng chân. |
| I-007 | 26 (`oms_0026.jpg`), ann=180 | Point14=(995.0,363.7) vẫn trong khung ảnh nhưng `occluded=1` và `outside=1`. Cờ `pose_occ_out`; giữ `occluded=1`, sửa `outside=0`. |
| I-008 | 31 (`oms_0031.jpg`), ann=206 | Person ở S3 không có dòng pose nào trong `pose_points.csv`. Cờ `thieu_pose`; bổ sung skeleton 17 điểm, gán `UNCERTAIN_SCOPE` nếu thấy dưới 6 điểm. |
| I-041 | 19 (`oms_0019.jpg`), ann=131;132 | Hai mask dây ngang ở S1 chồng 91.6% diện tích (1806/1971 px). Cờ `mat_na_trung`; xóa một mask trùng, giữ ann131 hoặc ann132. |

Bằng chứng chi tiết và quyết định được ghi tại `ket-qua/issue_list.csv`; ảnh gốc nằm trong `lo/CAB-B01/oms/anh/`.

## Điều rút ra

Cờ tự động là điểm bắt đầu để kiểm tra, không thay thế việc đối chiếu ảnh. Chẳng hạn, với I-001 cần xác định vị trí thực tế của từng người theo vùng ghế trước khi kết luận trùng ghế; ann18 thực tế ở S4, còn thuộc tính S5 mới là phần sai. Với các cờ thiếu thuộc tính hoặc mask, cần kiểm tra ảnh và annotation liên quan để phân biệt dữ liệu thật sự thiếu với trường hợp không đủ căn cứ. Các thay đổi annotation cần được thực hiện và kiểm tra lại trên dữ liệu nguồn trước khi bàn giao.
