# Báo cáo cá nhân · Day 23

- MSSV: 2A202603151
- Họ và tên: Trần Đức Hải
- Tên nhóm: N009

## Phần việc và bằng chứng

- Phụ trách **Việc 1 — script và tích hợp**. Hoàn thành các TODO-1 đến TODO-7 trong `src/kiem_cabin.py`. Đọc quy ước nhãn tại `src/cabin_chuan.py` và mã quy tắc tại `docs/ma-quy-tac.md`.
- Chạy script trên lô luyện `luyen/CAB-L01`, sinh `r_luyen.csv` và đối chiếu bằng `src/cham_report.py` với đáp án chuẩn. Kết quả lần chạy cuối: phần bắt buộc precision **100%**, recall **100% (26/26)**, đạt **40/40 điểm**; phần điểm cộng recall **5/5**, precision **62,5%**. Các cờ điểm cộng chưa khớp cần được người kiểm mở ảnh xác nhận trước khi kết luận.

## Điều rút ra

Report tự động là danh sách câu hỏi để kiểm tra, không phải là kết luận sửa nhãn. Ví dụ, cờ thiếu person bên trong ghế trẻ em có thể là lỗi bỏ sót trẻ, nhưng cũng có thể là trường hợp ghế trống được tính hợp lệ. Vì vậy cần phải ghi bằng chứng vào issue list trước khi đề xuất sửa.
