# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Đào Vũ Ngọc Anh (2A202603071 · N009 — cùng Trần Đức Hải, Phạm Quang Nam, Nguyễn Sơn Tùng)   Ngày: 2026-12-09   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra · Day23 Hồ sơ & QC cabin

## 1. Máy quét gì

Script `src/kiem_cabin.py` (hoàn thiện đủ `TODO-1..7` và 4 nhóm quy tắc nâng cao; tự chấm lô luyện `luyen/CAB-L01` đạt **Recall bắt buộc 100,0% (26/26), Precision bắt buộc 100,0% — 40/40 điểm**, Recall điểm cộng **100,0% (5/5)**) đã quét toàn bộ lô `lo/CAB-B01` và xuất `ket-qua/report_CAB-B01.csv` (**tổng 75 cờ**, gồm **48 cờ mức cao**, 20 mức tb, 7 mức thấp):

| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---:|---:|
| Hồ sơ (manifest, người tham gia, phiếu, chia tập, ma trận) | 354 dòng manifest (300 thật, 54 synthetic) · 110 người · 56 phiếu · 15 ô ma trận | 29 | 26 |
| DMS (frame, sự kiện, Bài 3 — 50 điểm) | 8 clip / 2.880 frame · 11 dòng sự kiện · 143.695 dòng điểm | 24 | 13 |
| OMS (Bài 1, Bài 2, Bài 4) | 40 ảnh / 264 nhãn COCO · 1.632 dòng pose | 22 | 9 |
| **Tổng cộng** | **354 dòng hồ sơ · 8 clip DMS · 40 ảnh OMS** | **75** | **48** |

## 2. Người xem gì

- **Đã mở ảnh/video/đối chiếu bảng:** **50 cờ** (lưu chi tiết tại `ket-qua/issue_list.csv` kèm 20 ảnh cắt/biểu đồ trong `ket-qua/issue/`).
  - **Cách chọn mẫu:** Kiểm **100% cờ OMS mức `cao`** (9/9 cờ: `I-001`..`I-008`, `I-041`) + 9 cờ OMS mức `tb`/`thap` tiêu biểu (`I-038`..`I-040`, `I-042`..`I-046`, `I-050`); 19 cờ DMS/Bài 3 đại diện đủ mọi quy tắc kể cả ca "cờ đúng nhưng sửa khác chỗ" (`I-013`, `I-015`) và ca đối chứng hợp lệ (`I-025`); 13 cờ Hồ sơ bao phủ đủ 100% loại lỗi danh tính, phiếu đồng ý, chia tập và ma trận phủ (`I-026`..`I-037`, `I-049`).
- **Trong số đã mở:** **46 lỗi thật (`loi_that`)**, **4 ca hợp lệ (`hop_le`: `I-025`, `I-039`, `I-040`, `I-050`)** → **precision ước lượng = 46/50 = 92,0%** (riêng các quy tắc bắt buộc trong mẫu mở: **39/39 = 100%**).
- **Mẫu kiểm tay ngoài cờ (ảnh/clip/dòng KHÔNG bị cờ):** **22 mục**, gồm:
  - **5 ảnh OMS không bị cờ:** `oms_0001` (2 người lớn S1/S2 chuẩn), `oms_0007` (ngoại lệ người lớn bế trẻ ở S3 hợp lệ), `oms_0014` (trẻ ngồi trong ghế trẻ em S4 với `can_review=true` hợp lệ), `oms_0024` (khách S2 khoanh tay, mặt nạ dây đã cắt chừa vùng tay hợp lệ), `oms_0029` (5 điểm Visible có đủ `scope=UNCERTAIN_SCOPE` hợp lệ).
  - **2 đoạn/frame DMS không bị cờ:** `cab_1001` f060 (ngáp thật khớp nhãn và 50 điểm), `cab_1005` f060 (`mouth=talk` hợp lệ, không bị MAR cờ nhầm).
  - **15 dòng Hồ sơ không bị cờ:** `cab_2019.mp4` (`ghi_chu="GPS tắt khi thu"`, hợp lệ), 9 dòng `real` có phiếu hiệu lực (`cab_1001..1008`, `cab_2009`), 5 dòng `synth` ở tập `train` trống `consent_id` (`syn_0004..0008`).
  - **Kết quả:** thấy **0 lỗi** trên 22 mục kiểm ngoài cờ → ước lượng lỗi lọt ≈ **0%** (tuy nhiên cỡ mẫu kiểm tay còn nhỏ nên vẫn cần lưu ý nguy cơ bỏ lọt các lỗi định tính mà script không quét được).

## 3. Rủi ro đã biết (nói thật phần còn lọt)

- **Loại lỗi script không thấy được:**
  - Hộp `person` / `child_seat` / `item` bị vẽ hơi lỏng/chặt hoặc lệch viền nhẹ nhưng vẫn thuộc đúng ghế; vật bỏ quên (`item`) bị bỏ sót hoàn toàn (không có box nên không có cờ).
  - Người ngồi tự do không có ghế trẻ em mà bị bỏ sót hoàn toàn cả box lẫn pose (chỉ phát hiện được bằng kiểm tay).
  - Nhãn ngữ nghĩa DMS sai tinh vi giữa các giá trị hợp lệ (ví dụ `head=left` vs `front`, `gaze=mirror` vs `cluster`, `mouth=talk` vs `closed` khi MAR nhỏ) hoặc quên bật `can_review` ở ca khó không phải trẻ em.
  - Lệch điểm landmark/pose nhỏ (< 10% bề rộng mặt) hoặc biến thể tên thật/PII nằm ngoài danh sách họ phổ biến và mẫu biển số tiêu chuẩn.
- **Quy tắc còn báo nhầm nhiều (và giới hạn của 4 nhóm quy tắc nâng cao):**
  - `ghe_tre_khong_tre` (OMS nâng cao, mức `thap`): tạo 4/6 cờ trên ghế trẻ em trống hợp lệ (`oms_0010` `I-040`, `oms_0018` `I-050`, `oms_0037`, `oms_0039`) và 1 cờ hệ quả (`oms_0015` `I-039`), vì script không tự nhìn pixel ảnh để phân biệt ghế trống hay trẻ bị bỏ sót nhãn. Tuy nhiên vẫn bắt buộc giữ ở mức `thap` để người mở ảnh bắt được lỗi an toàn bỏ sót trẻ thật ở `oms_0036` (`I-045`).
  - `thu_tu_doc` (Vị trí Bài 3, mức `thap`): cờ nhầm đoạn `cab_1006` f122–188 (`I-025`) do kịch bản `DMS-06` ngẩng đầu (`head=up`) với camera táp-lô nhìn từ dưới lên khiến sống mũi rút ngắn ngang tầm mắt. Hướng sửa: bỏ qua hoặc hạ ưu tiên khi `head == "up"` kết hợp `camera == "taplo"`.
  - `seat_theo_hong` (OMS nâng cao): báo chồng trên các ca vốn đã bị `trung_ghe` (`oms_0003`) hoặc `ghe_tre_lech` (`oms_0015`), nhưng là tín hiệu đối chiếu tốt để bắt lỗi gán ghế theo đầu nghiêng (`oms_0038` `I-046`).
  - `danh_tinh_*_nang_cao`, `mar_vs_nhan` & `lech_kich_ban`: đã phân tách tốt ca đối chứng hợp lệ (`cab_2019.mp4` `"GPS tắt khi thu"`, `cab_1005` `mouth=talk`) và bắt đúng lỗi thật (`I-024`, `I-027`, `I-028`, `I-048`, `I-049`), nhưng ngưỡng `MAR >= 0.6` có thể nhạy cảm với người mở miệng nói lớn; `lech_kich_ban` chỉ đếm số sự kiện theo loại nên cần kết hợp `mar_vs_nhan` và `su_kien_vs_frame` để tránh lỗi bù trừ.

## 4. Quyết định lô: Release / Hold / Rework

- **Quyết định:** **REWORK** *(Tạm giữ lô, tuyệt đối không Release cho tới khi xử lý triệt để các lỗi chặn và chạy lại QC)*.
- **Lý do (dẫn mã issue):**
  1. **Vi phạm pháp lý, đồng ý và quyền riêng tư (chặn cứng — Ô 2):** 5 clip của `P021` (`cab_2042, 2051, 2184, 2220, 2279`) vẫn còn trong manifest dù phiếu `C021` đã rút ngày 2026-12-01 (`I-031`); 2 clip thật chưa có phiếu (`I-029`, `I-030`); 9 clip có phiếu không hợp lệ do nhân viên tick hộ hoặc thiếu mục `rut_lai` (`I-032`, `I-034`); 1 clip gắn nhầm mã phiếu người khác (`I-033`); 5 dòng lộ danh tính/vị trí/biển số xe (`I-026`, `I-027`, `I-028`, `I-049` và `cab_2252.mp4`).
  2. **Vi phạm tính toàn vẹn chia tập & thiếu phủ kịch bản (Ô 1 & Ô 3):** 3 ảnh synthetic lẫn vào tập `test` (`I-035`), rò rỉ người tham gia `P002` xuất hiện ở cả `train` và `test` (`I-036`), và 3 ô ma trận khẩu trang chưa đạt mục tiêu 10 clip thật — đặc biệt ô `khau_trang|nang_gat` trống hoàn toàn 0/10 (`I-037`).
  3. **Lỗi nhãn an toàn và kỹ thuật mức cao ở OMS & DMS:** bỏ sót hoàn toàn box `person` và pose cho trẻ em đang ngồi trong ghế trẻ em S3 (`I-045`), gán nhầm `age=child` ở ghế lái S1 (`I-002`), trùng ghế người lớn (`I-001`), thiếu/trùng/phủ tay mặt nạ dây an toàn (`I-004`, `I-041`, `I-042`), đảo L/R, thiếu pose, thiếu `UNCERTAIN_SCOPE` và đoán `belt=fastened` khi che ngực (`I-005`..`I-008`, `I-043`, `I-044`, `I-046`, `I-038`); nhiều lỗi sự kiện DMS, nhãn mắt sai, lóa kính landmark, nhảy điểm, thiếu skeleton và ngáp bị bỏ sót (`I-009`..`I-024`, `I-047`, `I-048`).
- **Việc phải xong trước khi gửi khách:**
  1. **Hồ sơ & pháp lý (ưu tiên số 1):** Xoá vĩnh viễn 5 clip của `P021` cùng nhãn liên quan, ghi log rút đồng ý và thông báo team model (`I-031`); cách ly tạm giữ các clip thiếu phiếu hoặc phiếu không hợp lệ của `P035`, `P039`, `P045`, `P026` cho đến khi có phiếu hợp lệ (`I-029`, `I-030`, `I-032`, `I-034`); sửa `consent_id` cho `cab_2094.mp4` (`I-033`); đổi tên file & xoá sạch tọa độ/biển số khỏi `manifest.csv` và `chia_tap.csv` (`I-026`..`I-028`, `I-049`).
  2. **Chia tập & độ phủ:** Chuyển `syn_0001..0003.png` sang `train` (`I-035`); gom toàn bộ 6 clip của `P002` về cùng một tập (`I-036`); lên kế hoạch thu bổ sung tối thiểu 15 clip thật đeo khẩu trang (`10` `nang_gat`, `3` `dem_ir`, `2` `ham` — `I-037`).
  3. **Sửa nhãn DMS & Bài 3:** Sửa toàn bộ lỗi bảng `events.csv`, `frames.csv` và `face_points.csv` theo đúng phân loại sửa gốc tại `I-009`..`I-024`, `I-047`, `I-048` (lưu ý sửa đúng điểm landmark ở `I-015` và sửa đúng nhãn frame ở `I-013`, giữ nguyên `I-025`).
  4. **Sửa nhãn OMS (Bài 1, 2, 4):** Bổ sung `person` + pose cho trẻ ở `oms_0036` (`I-045`), sửa thuộc tính `seat/age/belt` (`I-001`..`I-003`, `I-038`, `I-044`, `I-046`), bổ sung/cắt/xoá trùng mặt nạ dây (`I-004`, `I-041`, `I-042`), sửa đảo L/R, `outside`, thiếu pose và gán `UNCERTAIN_SCOPE` (`I-005`..`I-008`, `I-043`).
  5. **Nghiệm thu lại:** Sau rework, chạy lại `python src/kiem_cabin.py lo/CAB-B01`, xác nhận 0 cờ mức `cao` còn tồn đọng và kiểm chéo lại mẫu ngẫu nhiên trước khi đổi quyết định sang **Release**.
