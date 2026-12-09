"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Bắt dạng Ho_Ten và GPS kèm toạ độ (tránh cờ nhầm 'GPS tắt')."""
    bt = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+|(?i:\bgps\b)[^0-9\n]{0,10}[-+]?\d{1,2}\.\d{3,}\s*[,; ]\s*[-+]?\d{2,3}\.\d{3,}")
    for r in L["manifest"]:
        if bt.search(r["file"] + " " + r["ghi_chu"]):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    cot_tick = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        cid, pid = r["consent_id"], r["person_id"]
        if not cid:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "Clip thật chưa có mã phiếu")
            continue
        p = L["phieu"].get(cid)
        if p is None:
            flag("hoso", r["file"], "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2", f"Không tìm thấy phiếu {cid}")
            continue
        if p["person_id"] != pid:
            flag("hoso", r["file"], "consent_id", "phieu_sai_nguoi", "cao", "Ô 2", f"Phiếu {cid} thuộc {p['person_id']}, clip thuộc {pid}")
            continue
        thieu = [k for k in cot_tick if p.get(k) != "1"]
        sai_nguoi_tick = p.get("nguoi_tick") != "nguoi_tham_gia"
        da_rut = p.get("trang_thai") == "da_rut"
        if thieu or sai_nguoi_tick or da_rut:
            ly_do = []
            if thieu: ly_do.append("ô chưa tick: " + ",".join(thieu))
            if sai_nguoi_tick: ly_do.append("nguoi_tick không phải nguoi_tham_gia")
            if da_rut: ly_do.append("phiếu đã rút")
            flag("hoso", r["file"], "consent_id", "phieu_khong_hop_le", "cao", "Ô 2", "; ".join(ly_do))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    taps_theo_nguoi = defaultdict(set)
    for r in L["manifest"]:
        split = L["chia_tap"].get(r["file"], "")
        if r["source"] in ("synthetic", "synth") and split == "test":
            flag("hoso", r["file"], "split", "synth_trong_test", "cao", "Ô 1", "Dữ liệu synthetic nằm trong test")
        if r["person_id"] and split in ("train", "test"):
            taps_theo_nguoi[r["person_id"]].add(split)
    for pid, taps in taps_theo_nguoi.items():
        if {"train", "test"} <= taps:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 1", "Cùng person_id xuất hiện ở train và test")

    dem = Counter()
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        person = L["nguoi"].get(r["person_id"], {})
        if person.get("phu_kien") and r["light"]:
            dem[(person["phu_kien"], r["light"])] += 1
    muc_tieu = int(L["muc_tieu"].get("muc_tieu_moi_o", 0))
    for phu_kien in L["muc_tieu"].get("hang", []):
        for light in L["muc_tieu"].get("cot", []):
            if dem[(phu_kien, light)] < muc_tieu:
                flag("hoso", "ma_tran", f"{phu_kien}|{light}", "o_thieu", "tb", "Ô 3",
                     f"Có {dem[(phu_kien, light)]} clip thật; mục tiêu {muc_tieu}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    nhan_cua_su_kien = {"eyes_closed": ("eye", "closed"), "yawn": ("mouth", "yawn"), "phone": ("gaze", "phone")}
    truong_hop_le = {"eye": "open half closed occluded".split(), "mouth": "closed talk yawn occluded".split(),
                     "head": "front left right down up".split(), "gaze": "road mirror cluster side phone".split()}
    for clip, rows in L["frames"].items():
        by_frame = {int(r["frame"]): r for r in rows}
        bad_vals = defaultdict(list)
        for r in rows:
            f = int(r["frame"])
            for col, allowed in truong_hop_le.items():
                if r.get(col) not in allowed:
                    bad_vals[(col, r.get(col))].append(f)
        for (col, val), fs_bad in bad_vals.items():
            for a, b in gop_frame(fs_bad):
                flag("dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "cao", "DMS", f"{col}={val!r} không hợp lệ")
        events = L["events"].get(clip, [])
        for e in events:
            start, end, kind = int(e["start"]), int(e["end"]), e["event"]
            if kind not in SU_KIEN:
                flag("dms", clip, f"{start}-{end}", "gia_tri_khong_hop_le", "cao", "DMS", f"event={kind!r} không hợp lệ")
                continue
            if kind not in nhan_cua_su_kien or end < start:
                continue
            # Hàm cơ bản dms_bang_su_kien đã báo riêng các sự kiện quá ngắn.
            if end - start + 1 < SO_FRAME_TOI_THIEU.get(kind, 1):
                continue
            col, value = nhan_cua_su_kien[kind]
            fs = [f for f in range(start, end + 1) if f in by_frame]
            matched = sum(by_frame[f].get(col) == value for f in fs)
            bad = [f for f in fs if kind == "eyes_closed" and by_frame[f].get("eye") == "open"]
            if bad or (kind != "eyes_closed" and fs and matched * 2 < len(fs)):
                flag("dms", clip, f"{start}-{end}", "su_kien_vs_frame", "cao", "DMS",
                     f"{kind}: {len(bad)} frame eye=open; nhãn khớp {matched}/{len(fs)}" if kind == "eyes_closed" else f"{kind}: nhãn khớp {matched}/{len(fs)} frame")
        # Hai sự kiện cùng loại có vùng giao nhau.
        for i, e1 in enumerate(events):
            for e2 in events[i + 1:]:
                if e1["event"] == e2["event"] and max(int(e1["start"]), int(e2["start"])) <= min(int(e1["end"]), int(e2["end"])):
                    flag("dms", clip, f"{max(int(e1['start']), int(e2['start']))}-{min(int(e1['end']), int(e2['end']))}",
                         "chong_lan", "cao", "DMS", f"Sự kiện {e1['event']} dòng {e1['row']} và {e2['row']} chồng nhau")
        for col, value, kind, minimum in (("eye", "closed", "eyes_closed", 16), ("mouth", "yawn", "yawn", 30), ("gaze", "phone", "phone", 30)):
            fs = [int(r["frame"]) for r in rows]
            vals = [r.get(col) == value for r in rows]
            for a, b in runs(vals):
                if b - a + 1 < minimum:
                    continue
                start, end = fs[a], fs[b]
                span = set(range(start, end + 1))
                covered = False
                for e in events:
                    if e["event"] != kind:
                        continue
                    event_start, event_end = sorted((int(e["start"]), int(e["end"])))
                    overlap = len(span & set(range(event_start, event_end + 1)))
                    if overlap * 2 >= len(span):
                        covered = True
                        break
                if not covered:
                    flag("dms", clip, f"{start}-{end}", "frame_thieu_su_kien", "cao", "DMS", f"Đoạn {col}={value} dài {len(span)} frame chưa có event phủ đủ một nửa")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip, rows in L["frames"].items():
        by_frame = {int(r["frame"]): r for r in rows}
        ears = {eye: {} for eye in ("mattrai", "matphai")}
        for r in rows:
            f = int(r["frame"])
            points = diem_dung_duoc(L, clip, f)
            for eye in ears:
                value = ear_mat(points, eye)
                if value is not None: ears[eye][f] = value
        for eye, values in ears.items():
            opened = [values[int(r["frame"])] for r in rows if r.get("eye") == "open" and int(r["frame"]) in values]
            if not opened: continue
            threshold = statistics.median(opened) * .45
            flagged = [int(r["frame"]) for r in rows if r.get("eye") == "open" and int(r["frame"]) in values and values[int(r["frame"])] < threshold]
            for a, b in gop_frame(flagged):
                if b - a + 1 >= 5:
                    flag("dms", clip, f"{a}-{b}", "ear_vs_nhan", "tb", "DMS × Bài 3", f"{eye}: EAR dưới 45% trung vị mắt mở của clip")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    loi_theo_doan = defaultdict(lambda: defaultdict(set))
    for (clip, frame), points in L["diem"].items():
        by_id = defaultdict(list)
        by_group_id = defaultdict(list)
        for p in points:
            pid = int(p["point_id"])
            by_id[pid].append(p)
            by_group_id[(p.get("group", ""), pid)].append(p)
        for (grp, pid), vals in by_group_id.items():
            if len(vals) > 1:
                loi_theo_doan[(clip, "trung_point_id", f"point_id={pid} lặp trong group {grp or 'F1'}")][frame].add(pid)
        present = set(by_id)
        for name, ids in SKELETON.items():
            if not present.intersection(ids):
                loi_theo_doan[(clip, "thieu_skeleton", f"Thiếu toàn bộ skeleton {name}")][frame].add(name)
        for p in points:
            if p["occluded"] == "1" and p["outside"] == "1":
                loi_theo_doan[(clip, "occ_va_out", f"point_id={p['point_id']} vừa occluded vừa outside")][frame].add(p["point_id"])
        for label, ids in (("mattrai/matphai", (range(14, 22), range(22, 30))), ("longmaytrai/longmayphai", (range(0, 5), range(5, 10)))):
            means = []
            for group in ids:
                xs = [float(p["x"]) for pid in group for p in by_id.get(pid, []) if p["x"] and p["outside"] == "0"]
                means.append(sum(xs) / len(xs) if xs else None)
            if all(x is not None for x in means) and means[0] >= means[1]:
                loi_theo_doan[(clip, "dao_trai_phai", f"Sai thứ tự trái/phải ảnh ở {label}")][frame].add(label)
    for (clip, rule, detail), frame_data in loi_theo_doan.items():
        for a, b in gop_frame(frame_data):
            flag("dms", clip, f"{a}-{b}", rule, "tb" if rule == "thieu_skeleton" else "cao", "Bài 3", detail)

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    import numpy as np
    from PIL import Image, ImageDraw
    ten = L["ten_lop"]
    img_size = {im["id"]: (int(im.get("width", 1280)), int(im.get("height", 800))) for im in L["coco"].get("images", [])}
    for img, anns in L["anh"].items():
        w, h = img_size.get(img, (1280, 800))
        by_cat = defaultdict(list)
        for a in anns: by_cat[ten[a["category_id"]]].append(a)
        all_belts = [a for a in by_cat["seatbelt"] if a.get("segmentation")]
        diag_belts = [a for a in all_belts if a.get("attributes", {}).get("part") == "diagonal"]
        for p in by_cat["person"]:
            at = p.get("attributes", {}); seat = at.get("seat")
            seat_belts = [b for b in diag_belts if b.get("attributes", {}).get("seat") == seat]
            if at.get("belt") == "fastened" and not seat_belts and not at.get("occluded", False):
                flag("oms", img, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2", f"person belt=fastened, ghế {seat} không có mask diagonal")
            # Kiểm tra cổ tay Visible (10, 11) có rơi vào vùng pixel mặt nạ dây chéo không.
            for wrist in (10, 11):
                point = L["pose"].get(p["id"], {}).get(wrist)
                if not point or point["x"] == "" or point["y"] == "" or point["occluded"] == "1" or point["outside"] == "1": continue
                x, y = round(float(point["x"])), round(float(point["y"]))
                for belt in seat_belts:
                    mask = Image.new("1", (w, h))
                    for poly in belt["segmentation"]:
                        ImageDraw.Draw(mask).polygon(list(zip(poly[::2], poly[1::2])), fill=1)
                    if 0 <= x < w and 0 <= y < h and mask.getpixel((x, y)):
                        flag("oms", img, f"ann={belt['id']};{p['id']}", "mat_na_phu_tay", "tb", "Bài 2", f"cổ tay pose {wrist} nằm trong dây chéo")
        masks = []
        for belt in all_belts:
            mask = Image.new("1", (w, h))
            for poly in belt["segmentation"]:
                ImageDraw.Draw(mask).polygon(list(zip(poly[::2], poly[1::2])), fill=1)
            arr = np.asarray(mask, dtype=bool); masks.append((belt, arr, int(arr.sum())))
        for i, (a, ma, area_a) in enumerate(masks):
            for b, mb, area_b in masks[i + 1:]:
                overlap = int(np.logical_and(ma, mb).sum())
                if min(area_a, area_b) and overlap / min(area_a, area_b) > .30:
                    pa, pb = a.get("attributes", {}).get("part", "?"), b.get("attributes", {}).get("part", "?")
                    flag("oms", img, f"ann={a['id']};{b['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"Hai mask ({pa}/{pb}) trùng {overlap/min(area_a, area_b):.0%} diện tích mask nhỏ")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    for img, anns in L["anh"].items():
        persons = [a for a in anns if L["ten_lop"][a["category_id"]] == "person"]
        for p in persons:
            points = L["pose"].get(p["id"], {})
            if not points:
                flag("oms", img, f"ann={p['id']}", "thieu_pose", "cao", "Bài 4", "person không có skeleton pose")
                continue
            for pid, pt in points.items():
                if pt["occluded"] == "1" and pt["outside"] == "1":
                    flag("oms", img, f"ann={p['id']}", "pose_occ_out", "cao", "Bài 4", f"point {pid} vừa occluded vừa outside")
            visible = {pid: pt for pid, pt in points.items() if pt["x"] and pt["y"] and pt["occluded"] == "0" and pt["outside"] == "0"}
            has_head = any(pid in MOC_DAU and points[pid].get("x") and points[pid].get("outside") == "0" for pid in points)
            scope = next((pt.get("scope", "") for pt in points.values() if pt.get("scope")), "")
            if has_head and len(visible) < NGUONG_POSE_VISIBLE and scope != "UNCERTAIN_SCOPE":
                flag("oms", img, f"ann={p['id']}", "pose_thieu_scope", "tb", "Bài 4", f"Chỉ {len(visible)} điểm Visible, scope={scope or '(trống)'}")
            for left, right in ((7, 6), (13, 12)):
                if left in visible and right in visible and float(visible[left]["x"]) >= float(visible[right]["x"]):
                    flag("oms", img, f"ann={p['id']}", "pose_dao_lr", "cao", "Bài 4", f"x({left}) phải nhỏ hơn x({right}) theo ảnh")

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    ten = re.compile(r"(?i)\b(?:tran|nguyen|le|pham|hoang|huynh|phan|vu|vo|dang|bui|do|ho)\.[a-z]+\.[a-z]+(?:_[a-z0-9]+)?")
    gps = re.compile(r"(?<!\d)(?:[-+]?\d{1,2}\.\d{3,})\s*[,; ]\s*[-+]?\d{2,3}\.\d{3,}(?!\d)")
    gps_co_chu = re.compile(r"(?i)\bgps\b[^0-9\n]{0,10}[-+]?\d{1,2}\.\d{3,}\s*[,; ]\s*[-+]?\d{2,3}\.\d{3,}")
    bien_so = re.compile(r"\b\d{2}[A-Z]-\d{3}\.\d{2}\b")
    for r in L["manifest"]:
        value = r["file"] + " " + r["ghi_chu"]
        if ten.search(value): flag("hoso", r["file"], "file+ghi_chu", "danh_tinh_ten_nang_cao", "cao", "Ô 2", "Tên thật dạng họ.tên.tên")
        if gps.search(value) and not gps_co_chu.search(value): flag("hoso", r["file"], "file+ghi_chu", "danh_tinh_gps_nang_cao", "cao", "Ô 2", "Có tọa độ không kèm chữ GPS")
        if bien_so.search(value): flag("hoso", r["file"], "file+ghi_chu", "danh_tinh_bien_so", "cao", "Ô 2", "Có dạng biển số xe")

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    for clip, rows in L["frames"].items():
        high = []
        for r in rows:
            f = int(r["frame"])
            value = mar(diem_dung_duoc(L, clip, f))
            if value is not None and value >= 0.6 and r.get("mouth") != "yawn": high.append(f)
        for a, b in gop_frame(high):
            if b - a + 1 >= 10:
                flag("dms", clip, f"{a}-{b}", "mar_vs_nhan", "tb", "DMS × Bài 3", "MAR cao nhưng mouth không phải yawn")
        manifest = next((r for r in L["manifest"] if os.path.splitext(r["file"])[0] == clip), None)
        if manifest:
            scenario = L["kich_ban"].get(manifest["scenario"], {})
            raw_exp = (scenario.get("su_kien_ky_vong") or "").strip()
            if not raw_exp:
                continue
            expected = Counter()
            if raw_exp != "-":
                for part in raw_exp.split(";"):
                    part = part.strip()
                    if "=" in part:
                        k, v = part.split("=", 1)
                        expected[k.strip()] += int(v.strip())
            actual = Counter(e["event"] for e in L["events"].get(clip, []))
            if expected != actual:
                exp_txt = ", ".join(f"{k}={v}" for k, v in sorted(expected.items())) or "0 sự kiện"
                act_txt = ", ".join(f"{k}={v}" for k, v in sorted(actual.items())) or "0 sự kiện"
                flag("dms", clip, "", "lech_kich_ban", "tb", "Ô 1", f"Kịch bản {manifest['scenario']} kỳ vọng {exp_txt}, thực tế {act_txt}")

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        seats = [a for a in anns if ten[a["category_id"]] == "child_seat"]
        children = [p for p in persons if p.get("attributes", {}).get("age") == "child"]
        for p in persons:
            at = p.get("attributes", {}); pid = p["id"]
            pts = L["pose"].get(pid, {})
            shoulders = [pts.get(i) for i in (6, 7)]
            visible_shoulders = [q for q in shoulders if q and q["x"] and q["y"] and q["occluded"] == "0" and q["outside"] == "0"]
            if pts and at.get("belt") == "fastened" and len(visible_shoulders) == 0:
                flag("oms", img, f"ann={pid}", "belt_khong_can_cu", "tb", "Bài 2", "belt=fastened nhưng cả hai vai không Visible")
            if len(pts) >= 13 and pts.get(12, {}).get("x") and pts.get(13, {}).get("x"):
                x = (float(pts[12]["x"]) + float(pts[13]["x"])) / 2
                y = (float(pts[12]["y"]) + float(pts[13]["y"])) / 2
                seat_by_hip = next((s for s, box in L["vung_ghe"].items() if box[0] <= x <= box[2] and box[1] <= y <= box[3]), None)
                if seat_by_hip and at.get("seat") and seat_by_hip != at["seat"]:
                    flag("oms", img, f"ann={pid}", "seat_theo_hong", "tb", "Bài 1 × Bài 4", f"seat={at['seat']}, hông nằm trong {seat_by_hip}")
        for seat in seats:
            seat_name = seat.get("attributes", {}).get("seat")
            sb = seat["bbox"]
            inside = [p for p in persons if p.get("attributes", {}).get("seat") != seat_name and
                      p["bbox"][0] < sb[0] + sb[2] and p["bbox"][0] + p["bbox"][2] > sb[0] and
                      p["bbox"][1] < sb[1] + sb[3] and p["bbox"][1] + p["bbox"][3] > sb[1]]
            if inside:
                flag("oms", img, "ann=" + ";".join(str(a["id"]) for a in [seat] + inside), "ghe_tre_lech", "tb", "Bài 1", f"Person giao vùng ghế trẻ em {seat_name} nhưng seat khác")
            if not any(p.get("attributes", {}).get("seat") == seat_name and p.get("attributes", {}).get("age") == "child" for p in children):
                flag("oms", img, f"ann={seat['id']}", "ghe_tre_khong_tre", "thap", "Bài 1", f"Ghế trẻ em {seat_name} không có person child cùng seat; cần xem ảnh")

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    for clip, rows in L["frames"].items():
        ngoai_hop = defaultdict(list)
        nhay_frames = []
        thu_tu_frames = []
        frame_pts = {}
        frame_width = {}
        for r in rows:
            f = int(r["frame"]); box = [float(r[k]) for k in ("face_x1", "face_y1", "face_x2", "face_y2")]
            frame_width[f] = max(1.0, box[2] - box[0])
            pts = L["diem"].get((clip, f), [])
            usable = {int(p["point_id"]): (float(p["x"]), float(p["y"])) for p in pts if p["x"] and p["y"] and p["outside"] == "0"}
            frame_pts[f] = usable
            for pid, (px, py) in usable.items():
                if not (box[0] <= px <= box[2] and box[1] <= py <= box[3]):
                    ngoai_hop[pid].append(f)
            groups = {name: [py for pid, (_, py) in usable.items() if pid in ids]
                      for name, ids in (("mat", range(14, 30)), ("mui", range(10, 14)), ("mieng", range(30, 50)))}
            if all(groups[k] for k in groups):
                means = [sum(groups[k]) / len(groups[k]) for k in ("mat", "mui", "mieng")]
                if not (means[0] < means[1] < means[2]):
                    thu_tu_frames.append(f)
        fs_sorted = sorted(frame_pts)
        for idx in range(1, len(fs_sorted)):
            pf, f = fs_sorted[idx - 1], fs_sorted[idx]
            width = frame_width[f]
            old, cur = frame_pts[pf], frame_pts[f]
            displacements = [math.hypot(cur[pid][0] - old[pid][0], cur[pid][1] - old[pid][1]) for pid in cur if pid in old]
            jumped = [d for d in displacements if d > .1 * width]
            median = statistics.median(displacements) if displacements else 0
            if len(jumped) >= 5 and median <= .1 * width:
                # Nếu là bước nhảy quay về vị trí cũ sau 1 frame gai (f-2 ≈ f), bỏ qua bước nhảy về
                if idx >= 2 and fs_sorted[idx - 1] in nhay_frames:
                    ppf = fs_sorted[idx - 2]
                    d_back = [math.hypot(cur[pid][0] - frame_pts[ppf][pid][0], cur[pid][1] - frame_pts[ppf][pid][1])
                              for pid in cur if pid in frame_pts[ppf]]
                    if d_back and sum(d > .1 * width for d in d_back) < 5:
                        continue
                nhay_frames.append(f)
        for pid, fs in ngoai_hop.items():
            for a, b in gop_frame(fs):
                flag("dms", clip, f"{a}-{b}", "diem_ngoai_hop", "tb", "Bài 3", f"point_id={pid} nằm ngoài hộp mặt")
        for a, b in gop_frame(nhay_frames):
            flag("dms", clip, f"{a}-{b}", "nhay_diem", "tb", "Bài 3", "Skeleton nhảy quá 10% bề rộng mặt trong khi phần lớn điểm ổn định")
        for a, b in gop_frame(thu_tu_frames):
            flag("dms", clip, f"{a}-{b}", "thu_tu_doc", "thap", "Bài 3", "Thứ tự y mắt < mũi < miệng bất thường; cần kiểm ảnh")

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
