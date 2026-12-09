"""Unit tests cho bộ thử 5 ca sai / 5 ca đúng (ket-qua/prompt_ai.md) và các lỗi đã sửa."""

import sys
import unittest
from collections import defaultdict
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import kiem_cabin as qc


class PromptAiTodo1Test(unittest.TestCase):
    """Bộ thử 5 ca SAI cố ý và 5 ca ĐÚNG cho quy tắc TODO-1 (todo1_hoso_phieu)."""

    def setUp(self):
        self.phieu = {
            "C901": {
                "consent_id": "C901", "person_id": "P901", "phien_ban": "v2",
                "muc_dich": "1", "du_lieu": "1", "thoi_han": "1",
                "rut_lai": "1", "lien_he": "1", "don_vi": "1",
                "nguoi_tick": "nguoi_tham_gia", "trang_thai": "hieu_luc", "ngay_rut": "",
            },
            "C903": {
                "consent_id": "C903", "person_id": "P903", "phien_ban": "v2",
                "muc_dich": "1", "du_lieu": "1", "thoi_han": "1",
                "rut_lai": "0", "lien_he": "1", "don_vi": "1",
                "nguoi_tick": "nguoi_tham_gia", "trang_thai": "hieu_luc", "ngay_rut": "",
            },
            "C904": {
                "consent_id": "C904", "person_id": "P904", "phien_ban": "v2",
                "muc_dich": "1", "du_lieu": "1", "thoi_han": "1",
                "rut_lai": "1", "lien_he": "1", "don_vi": "1",
                "nguoi_tick": "nguoi_tham_gia", "trang_thai": "da_rut", "ngay_rut": "2026-12-01",
            },
            "C905": {
                "consent_id": "C905", "person_id": "P905", "phien_ban": "v2",
                "muc_dich": "1", "du_lieu": "1", "thoi_han": "1",
                "rut_lai": "1", "lien_he": "1", "don_vi": "1",
                "nguoi_tick": "nguoi_tham_gia", "trang_thai": "hieu_luc", "ngay_rut": "",
            },
        }

    def test_5_ca_sai_co_y_ra_du_5_co(self):
        manifest_sai = [
            {"file": "s1_thieu_phieu.mp4", "person_id": "P901", "source": "real", "consent_id": "", "ghi_chu": "đã đồng ý miệng"},
            {"file": "s2_khong_ton_tai.mp4", "person_id": "P901", "source": "real", "consent_id": "C999", "ghi_chu": ""},
            {"file": "s3_sai_nguoi.mp4", "person_id": "P902", "source": "real", "consent_id": "C901", "ghi_chu": ""},
            {"file": "s4_thieu_tick.mp4", "person_id": "P903", "source": "real", "consent_id": "C903", "ghi_chu": ""},
            {"file": "s5_da_rut.mp4", "person_id": "P904", "source": "real", "consent_id": "C904", "ghi_chu": ""},
        ]
        with patch.object(qc, "FLAGS", []):
            qc.todo1_hoso_phieu({"manifest": manifest_sai, "phieu": self.phieu})
            self.assertEqual(len(qc.FLAGS), 5)
            got = [(f["doi_tuong"], f["quy_tac"]) for f in qc.FLAGS]
            self.assertEqual(got, [
                ("s1_thieu_phieu.mp4", "thieu_phieu"),
                ("s2_khong_ton_tai.mp4", "phieu_khong_ton_tai"),
                ("s3_sai_nguoi.mp4", "phieu_sai_nguoi"),
                ("s4_thieu_tick.mp4", "phieu_khong_hop_le"),
                ("s5_da_rut.mp4", "phieu_khong_hop_le"),
            ])

    def test_5_ca_dung_ra_0_co(self):
        manifest_dung = [
            {"file": "d1_real_hop_le.mp4", "person_id": "P901", "source": "real", "consent_id": "C901", "ghi_chu": ""},
            {"file": "d2_real_cung_phieu.mp4", "person_id": "P901", "source": "real", "consent_id": "C901", "ghi_chu": ""},
            {"file": "d3_synth_khong_phieu.png", "person_id": "", "source": "synth", "consent_id": "", "ghi_chu": ""},
            {"file": "d4_synthetic_khong_phieu.png", "person_id": "SYN01", "source": "synthetic", "consent_id": "", "ghi_chu": ""},
            {"file": "d5_real_gps_tat.mp4", "person_id": "P905", "source": "real", "consent_id": "C905", "ghi_chu": "GPS tắt khi thu"},
        ]
        with patch.object(qc, "FLAGS", []):
            qc.todo1_hoso_phieu({"manifest": manifest_dung, "phieu": self.phieu})
            self.assertEqual(len(qc.FLAGS), 0)


class RegressionFixTest(unittest.TestCase):
    """Kiểm thử hồi quy cho các lỗi đã sửa trong src/kiem_cabin.py."""

    def test_mat_na_trung_bat_duoc_cap_lap_lap(self):
        L = {
            "ten_lop": {4: "seatbelt"},
            "coco": {"images": [{"id": 19, "width": 1280, "height": 800}]},
            "anh": {
                19: [
                    {"id": 131, "category_id": 4, "attributes": {"part": "lap", "seat": "S1"},
                     "segmentation": [[100, 100, 200, 100, 200, 120, 100, 120]]},
                    {"id": 132, "category_id": 4, "attributes": {"part": "lap", "seat": "S1"},
                     "segmentation": [[102, 100, 202, 100, 202, 120, 102, 120]]},
                ]
            },
            "pose": {},
        }
        with patch.object(qc, "FLAGS", []):
            qc.todo6_bai2_mat_na(L)
            self.assertEqual([f["quy_tac"] for f in qc.FLAGS], ["mat_na_trung"])

    def test_lech_kich_ban_parse_chuoi_su_kien(self):
        L = {
            "frames": {"cab_x": [{"frame": "0", "mouth": "closed"}]},
            "diem": defaultdict(list),
            "manifest": [{"file": "cab_x.mp4", "scenario": "DMS-03"}],
            "kich_ban": {"DMS-03": {"su_kien_ky_vong": "eyes_closed=2"}},
            "events": {"cab_x": [{"row": "1", "event": "eyes_closed", "start": "10", "end": "50"}]},
        }
        with patch.object(qc, "FLAGS", []):
            qc.tuychon_dms_mar_kich_ban(L)
            self.assertEqual([(f["quy_tac"], f["vi_tri"]) for f in qc.FLAGS], [("lech_kich_ban", "")])


if __name__ == "__main__":
    unittest.main()
