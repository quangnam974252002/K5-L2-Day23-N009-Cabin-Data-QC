# Nhóm Day 23 · Cabin Data QC

- Tên nhóm: N009
- Level/lớp: K5 · L2
- URL fork public: https://github.com/quangnam974252002/K5-L2-Day23-N009-Cabin-Data-QC

| MSSV | Họ và tên | Phần việc | Người kiểm chéo |
| --- | --- | --- | --- |
| 2A202603151 | Trần Đức Hải | Việc 1 · Script và tích hợp: hoàn thành TODO-1–7 và 4 nhóm quy tắc nâng cao trong `src/kiem_cabin.py`; chạy kiểm thử `luyen/CAB-L01`; xuất `ket-qua/report_CAB-B01.csv` | Đào Vũ Ngọc Anh |
| 2A202603111 | Phạm Quang Nam | Việc 2 · Kiểm DMS: đối chiếu cờ DMS và Bài 3 với video/frame và biểu đồ EAR/MAR; cắt ảnh bằng chứng; lập các dòng DMS (`I-009`–`I-025`, `I-047`, `I-048`) trong `ket-qua/issue_list.csv` | Nguyễn Sơn Tùng |
| 2A202603053 | Nguyễn Sơn Tùng | Việc 3 · Kiểm OMS: đối chiếu 100% cờ OMS mức `cao` và mẫu mức `tb`/`thap` trên ảnh; ghi `image_id`, `annotation ID`, tọa độ/ảnh cắt; lập các dòng OMS (`I-001`–`I-008`, `I-038`–`I-046`, `I-050`) trong `ket-qua/issue_list.csv` | Phạm Quang Nam |
| 2A202603071 | Đào Vũ Ngọc Anh | Việc 4 · Hồ sơ và tổng hợp: đối chiếu toàn bộ cờ hồ sơ (`I-026`–`I-037`, `I-049`), kiểm chéo và sửa lỗi script (`mat_na_trung`, `lech_kich_ban`, gộp frame), chuẩn hóa `ket-qua/issue_list.csv`, soạn `ket-qua/prompt_ai.md` + test 5 sai/5 đúng (`tests/test_qc_rules.py`), kiểm mẫu ngoài cờ, hoàn thiện Ô 4 (`report/team/group_report.md`) và soát fork nộp bài | Trần Đức Hải |

| Việc | Người phụ trách | Bằng chứng |
| --- | --- | --- |
| Setup và tích hợp script | Trần Đức Hải (`2A202603151`) | `src/kiem_cabin.py`, `ket-qua/report_CAB-B01.csv` (75 cờ; `CAB-L01` đạt Recall 100%, Precision 100% — 40/40đ) |
| Đối chiếu cờ DMS, OMS và hồ sơ | Phạm Quang Nam (`2A202603111`), Nguyễn Sơn Tùng (`2A202603053`), Đào Vũ Ngọc Anh (`2A202603071`) | `ket-qua/issue_list.csv` (50 cờ đã xác nhận, 9/9 cờ OMS mức `cao`), 20 ảnh cắt/biểu đồ trong `ket-qua/issue/` |
| Tổng hợp Ô 4 và quyết định lô | Đào Vũ Ngọc Anh (`2A202603071`) | `report/team/group_report.md` (số liệu khớp 100% report tái tạo, kiểm tay 22 mẫu ngoài cờ, quyết định `REWORK` dẫn mã `I-xxx`) |
| Soát fork và hồ sơ nộp | Đào Vũ Ngọc Anh (`2A202603071`) | `TEAM.md`, `ket-qua/prompt_ai.md`, `tests/test_qc_rules.py` (12/12 test pass), đối chiếu tái tạo report khớp (0 thiếu, 0 thừa), dữ liệu `lo/` và `luyen/` nguyên vẹn |
