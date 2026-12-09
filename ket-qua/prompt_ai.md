# Quy tắc nhờ trợ lý AI viết — Kiểm phiếu đồng ý (`TODO-1`, `todo1_hoso_phieu`)

## 1. Prompt đủ 4 phần đã dùng

> **Lưu ý bảo mật:** Chỉ cung cấp schema bảng và dữ liệu giả lập ẩn danh; không gửi ảnh mặt, video hay thông tin cá nhân thật vào AI.

### Phần 1 · Dữ liệu vào
- `L["manifest"]`: danh sách dict đọc từ `hoso/manifest.csv`, gồm các cột: `file`, `person_id`, `scenario`, `camera`, `light`, `source` (`real` | `synth` | `synthetic`), `consent_id`, `ghi_chu`.
- `L["phieu"]`: dict ánh xạ `consent_id -> row` đọc từ `hoso/phieu_dong_y.csv`, gồm các cột: `consent_id`, `person_id`, `phien_ban`, `muc_dich`, `du_lieu`, `thoi_han`, `rut_lai`, `lien_he`, `don_vi` (mỗi ô `"1"` là đã tick, `"0"` là chưa tick), `nguoi_tick` (`nguoi_tham_gia` | `nhan_vien`), `trang_thai` (`hieu_luc` | `da_rut`), `ngay_rut`.

### Phần 2 · Quy tắc (chép nguyên từ guideline Day 23 · Ô 2)
Viết hàm `todo1_hoso_phieu(L)` thay thế cho hàm kiểm thiếu phiếu cơ bản:
1. Chỉ các dòng có `source == "real"` mới bắt buộc có phiếu đồng ý (dữ liệu `synth` / `synthetic` không có người thật nên **không được gắn cờ** khi `consent_id` rỗng).
2. Nếu clip `real` có `consent_id` rỗng → gắn cờ mã `thieu_phieu`.
3. Nếu `consent_id` không tồn tại trong `L["phieu"]` → gắn cờ mã `phieu_khong_ton_tai`.
4. Nếu `L["phieu"][consent_id]["person_id"] != row["person_id"]` → gắn cờ mã `phieu_sai_nguoi`.
5. Phiếu chỉ hợp lệ khi đồng thời thỏa mãn 3 điều kiện:
   - Đủ cả 6 ô tick `muc_dich`, `du_lieu`, `thoi_han`, `rut_lai`, `lien_he`, `don_vi` đều bằng `"1"`;
   - `nguoi_tick == "nguoi_tham_gia"` (đồng ý tự nguyện, không được nhân viên tick sẵn);
   - `trang_thai != "da_rut"` (người tham gia chưa rút đồng ý).
   Vi phạm bất kỳ điều kiện nào trong 3 điều kiện trên → gắn cờ mã `phieu_khong_hop_le`, ghi rõ lý do cụ thể trong cột `chi_tiet`.

### Phần 3 · Kết quả ra
Gọi hàm `flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet)` để ghi vào `ket-qua/report_CAB-B01.csv` với:
- `phan = "hoso"`
- `doi_tuong = r["file"]`
- `vi_tri = "consent_id"`
- `quy_tac` thuộc đúng 4 mã trong `docs/ma-quy-tac.md`: `thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi`, `phieu_khong_hop_le`
- `muc = "cao"`, `bai = "Ô 2"`, `chi_tiet` mô tả ngắn gọn nguyên nhân.

### Phần 4 · Ràng buộc
- Chỉ dùng thư viện chuẩn Python; không đọc ảnh/video; không sửa dữ liệu đầu vào.
- Giữ code ngắn gọn, dễ đọc (~25 dòng), mỗi clip lỗi chỉ xuất đúng 1 cờ rõ nguyên nhân đầu tiên/tổng hợp.

---

## 2. Code thu được và các chỗ nhóm đã phải sửa

Code chính thức đặt tại `src/kiem_cabin.py` (hàm `todo1_hoso_phieu`). Sau khi nhận bản nháp từ AI, nhóm rà soát và phải sửa **3 điểm quan trọng**:

1. **Bỏ lời gọi `hoso_thieu_phieu_co_ban` trong `main()`**: AI viết xong `todo1_hoso_phieu` nhưng vẫn giữ hàm `hoso_thieu_phieu_co_ban` trong danh sách chạy ở `main()`. Khi chạy thử trên `luyen/CAB-L01`, hàm cũ vẫn xả thêm **21 cờ nhầm trên ảnh synthetic** kéo tụt precision từ 100% xuống ~55%. Nhóm đã gỡ `hoso_thieu_phieu_co_ban` khỏi `main()`.
2. **Kiểm tra đồng thời 3 điều kiện hợp lệ phiếu thay vì `if/elif` dừng sớm**: Bản nháp ban đầu của AI dùng chuỗi `if/elif` nên nếu một phiếu vừa thiếu ô tick vừa `nguoi_tick=nhan_vien` sẽ mất chi tiết lý do thứ hai. Nhóm gom thành list `ly_do` để in đầy đủ mọi lỗi trên cùng 1 cờ `phieu_khong_hop_le`.
3. **Chuẩn hóa mã `quy_tac` khớp `docs/ma-quy-tac.md`**: Bản nháp AI tách `phieu_da_rut` và `tick_san` thành mã `quy_tac` riêng (đây là tên cột `loai` trong đáp án, không phải mã `quy_tac` của report). Nhóm đã đổi cả ba loại lỗi nội dung phiếu về đúng mã `phieu_khong_hop_le` theo bảng mã QC.

---

## 3. Kết quả thử trước khi tin (5 ca SAI cố ý + 5 ca ĐÚNG)

Bộ kiểm thử tự động được lưu và có thể chạy lại bất kỳ lúc nào bằng lệnh:
```sh
python -m unittest tests/test_qc_rules.py -v
```

### Bộ thử A · 5 dòng SAI cố ý (kỳ vọng: 5 cờ · thực tế: **5/5 cờ**)

| Mã ca | Dữ liệu giả lập đầu vào (`manifest` × `phieu_dong_y`) | Kỳ vọng | Kết quả script |
|---|---|---|---|
| S1 | `s1_thieu_phieu.mp4`, `source=real`, `consent_id=""`, `ghi_chu="đã đồng ý miệng"` | 1 cờ `thieu_phieu` | **Đạt** (`thieu_phieu`) |
| S2 | `s2_khong_ton_tai.mp4`, `source=real`, `consent_id="C999"` (không có trong bảng phiếu) | 1 cờ `phieu_khong_ton_tai` | **Đạt** (`phieu_khong_ton_tai`) |
| S3 | `s3_sai_nguoi.mp4`, `source=real`, `person_id="P902"`, `consent_id="C901"` (thuộc `P901`) | 1 cờ `phieu_sai_nguoi` | **Đạt** (`phieu_sai_nguoi`) |
| S4 | `s4_thieu_tick.mp4`, `source=real`, `consent_id="C903"` (`rut_lai="0"`) | 1 cờ `phieu_khong_hop_le` | **Đạt** (`phieu_khong_hop_le`) |
| S5 | `s5_da_rut.mp4`, `source=real`, `consent_id="C904"` (`trang_thai="da_rut"`) | 1 cờ `phieu_khong_hop_le` | **Đạt** (`phieu_khong_hop_le`) |

### Bộ thử B · 5 dòng ĐÚNG gồm ca bẫy (kỳ vọng: 0 cờ · thực tế: **0/5 cờ**)

| Mã ca | Dữ liệu giả lập đầu vào (`manifest` × `phieu_dong_y`) | Kỳ vọng | Kết quả script |
|---|---|---|---|
| D1 | `d1_real_hop_le.mp4`, `source=real`, `P901`, `C901` (đủ 6 ô `"1"`, `nguoi_tham_gia`, `hieu_luc`) | 0 cờ | **Đạt** (0 cờ) |
| D2 | `d2_real_cung_phieu.mp4`, `source=real`, `P901`, `C901` (nhiều clip dùng chung 1 phiếu hợp lệ) | 0 cờ | **Đạt** (0 cờ) |
| D3 | `d3_synth_khong_phieu.png`, `source=synth`, `person_id=""`, `consent_id=""` (bẫy synthetic) | 0 cờ | **Đạt** (0 cờ) |
| D4 | `d4_synthetic_khong_phieu.png`, `source=synthetic`, `person_id="SYN01"`, `consent_id=""` | 0 cờ | **Đạt** (0 cờ) |
| D5 | `d5_real_gps_tat.mp4`, `source=real`, `P905`, `C905` hợp lệ, `ghi_chu="GPS tắt khi thu"` | 0 cờ | **Đạt** (0 cờ) |

### Kết quả kiểm chứng trên lô luyện `luyen/CAB-L01` và lô chấm `lo/CAB-B01`
- Trên `luyen/CAB-L01`: toàn bộ 3 loại lỗi phiếu (`thieu_phieu`, `phieu_da_rut`, `phieu_thieu_muc`) đạt recall **100%**, và **0/21** dòng `synthetic` bị cờ nhầm (`synth_khong_phieu`: 0 cờ).
- Trên `lo/CAB-B01`: bắt đủ **17 cờ phiếu thật** (2 `thieu_phieu`, 1 `phieu_sai_nguoi`, 14 `phieu_khong_hop_le` thuộc 3 phiếu lỗi `C021` đã rút, `C026` thiếu tick `rut_lai`, `C045` nhân viên tick hộ) và **0/54** dòng `synth` bị cờ nhầm.
