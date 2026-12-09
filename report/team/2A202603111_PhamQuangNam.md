# Báo cáo cá nhân · Day 23

- MSSV: 2A202603111
- Họ và tên: Phạm Quang Nam
- Tên nhóm: N009

## Phần việc và bằng chứng

Phụ trách việc 2 — kiểm DMS: đối chiếu cờ với video/frame, xem bằng chứng và phân loại lỗi thật/cờ hợp lệ. Trong `ket-qua/issue_list.csv`, phần DMS gồm 19 dòng: I-009–I-025, I-047 và I-048; 18 dòng được xác nhận là lỗi thật, 1 dòng (I-025) là hợp lệ.

Đối chiếu `events.csv`, `frames.csv`, `face_points.csv` và `kich_ban.csv`; mở frame bằng `src/xem.py` và so với biểu đồ EAR/MAR. Các bằng chứng, frame/khoảng frame và quyết định được ghi theo từng issue trong `ket-qua/issue_list.csv`.

Một số trường hợp tiêu biểu:
- I-013/I-014: sự kiện nhắm mắt đúng nhưng nhãn frame 92–109 sai; cần sửa nhãn frame, không sửa sự kiện.
- I-015: cờ EAR lệch nhãn bắt nguồn từ landmark mắt bị lóa kính làm sai vị trí điểm; giữ `eye=open` và chỉnh landmark theo mí mắt.
- I-025: cờ `thu_tu_doc` trên `cab_1006` 122–188 là hợp lệ vì người đang ngẩng đầu (`head=up`) với camera táp-lô; không sửa nhãn.
- I-047/I-048: lần lượt là landmark môi ngoài nhảy tại frame 180 và sự kiện nhắm mắt lần hai bị thiếu ở `cab_1003` 230–277.

## Điều rút ra

Cờ tự động giúp khoanh vùng cần xem nhưng không tự quyết định chỗ cần sửa. Với I-015, nếu chỉ nhìn cờ EAR thì có thể sửa nhầm nhãn `eye=open` thành `closed`; đối chiếu frame cho thấy lỗi thực nằm ở landmark. Tương tự, I-013 cho thấy nhãn frame sai trong khi sự kiện đúng. Cần xác định nguyên nhân từ video/frame và các nguồn nhãn liên quan trước khi đề xuất sửa; đồng thời phân biệt lỗi dữ liệu với cờ hợp lệ như I-025.
