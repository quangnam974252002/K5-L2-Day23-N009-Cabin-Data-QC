# Báo cáo cá nhân · Day 23

- MSSV: 2A202603071
- Họ và tên: Đào Vũ Ngọc Anh
- Tên nhóm: N009

## Phần việc và bằng chứng

Mình phụ trách **Việc 4 · Hồ sơ và tổng hợp** cho lô `lo/CAB-B01`:

- **Kiểm cờ Hồ sơ:** Rà soát 6 bảng trong `lo/CAB-B01/hoso/` (`manifest.csv`, `nguoi_tham_gia.csv`, `phieu_dong_y.csv`, `chia_tap.csv`, `kich_ban.csv`, `muc_tieu.json`), xác nhận 13 dòng đại diện đủ các loại lỗi hồ sơ (`I-026`–`I-037`, `I-049` trong `ket-qua/issue_list.csv`), gồm lộ PII, 5 clip đã rút đồng ý của `P021` (bổ sung cả `cab_2279.mp4`), phiếu thiếu tick/tick hộ/sai người, 3 ảnh synthetic trong `test`, rò rỉ `P002` và 3 ô ma trận khẩu trang thiếu mục tiêu.
- **Kiểm chéo script & bổ sung issue:** Khi đối chiếu ngược `src/kiem_cabin.py` với dữ liệu `CAB-B01`, mình phát hiện và sửa 4 lỗi còn sót (`mat_na_trung` bỏ qua mặt nạ `lap` ở `oms_0019` `I-041`, `lech_kich_ban` parse sai chuỗi `su_kien_ky_vong` `I-048`, chưa gộp frame ở `thu_tu_doc`/`gia_tri_khong_hop_le`, và `belt_khong_can_cu` báo nhầm khi thiếu pose), đồng thời mở ảnh bổ sung bằng chứng các ca OMS/DMS quan trọng (`I-041`–`I-047`, `I-050`).
- **Prompt AI & Tổng hợp Ô 4:** Viết `ket-qua/prompt_ai.md` đủ 4 phần cho quy tắc `TODO-1` (`todo1_hoso_phieu`) kèm bộ test 5 sai / 5 đúng chạy tự động tại `tests/test_qc_rules.py` (12/12 test pass); kiểm tay 22 mục sạch ngoài cờ (5 ảnh OMS, 2 frame DMS, 15 dòng manifest), hoàn thiện Ô 4 `report/team/group_report.md` khớp 100% với `ket-qua/report_CAB-B01.csv` (75 cờ), cập nhật `TEAM.md` và soát fork trước khi nộp.

## Điều rút ra

- **Phải mở ảnh trước khi chốt cờ:** Quy tắc `ghe_tre_khong_tre` mức `thap` báo 6 cờ trên `CAB-B01`, nhưng mở ảnh ra mới thấy 4 ghế trẻ em trống hợp lệ (`I-040`, `I-050`, `oms_0037`, `oms_0039`), 1 ca hệ quả do gán nhầm ghế (`I-039`), và **1 lỗi thật rất nghiêm trọng ở `oms_0036` (`I-045`) là có trẻ em ngồi trong ghế S3 nhưng bị bỏ sót hoàn toàn nhãn `person` và `pose`**. Nếu bỏ qua cờ mức thấp hoặc xóa hàng loạt theo cờ đều sẽ sai.
- **Script đạt 100% trên lô luyện vẫn có thể lọt lỗi ở lô mới:** Trên `CAB-L01` không có ca trùng hai mặt nạ `lap/lap`, nên lỗi lọc thiếu `part` trong `todo6_bai2_mat_na` chỉ lộ ra khi kiểm chéo thẳng dữ liệu `CAB-B01`. Vì vậy khi QC luôn cần viết thêm test biên và kiểm mẫu ngoài cờ song song với chạy script.
