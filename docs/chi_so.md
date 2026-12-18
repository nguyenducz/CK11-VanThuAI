# Hợp đồng chỉ số

| Tên chỉ số | Dùng để quyết định | Tử số | Mẫu số | Xử lý trùng/thiếu/không chuẩn/ngoại lai | Nguồn, thời điểm | Người chịu trách nhiệm |
|---|---|---|---|---|---|---|
| Tỷ lệ phát hiện lỗi thể thức | Có dùng F1 để hỗ trợ văn thư không (≥ 90%) | Số cặp (tệp, mã lỗi) có nhãn mà hệ thống báo | Số cặp (tệp, mã lỗi) có nhãn | Một mã báo nhiều vị trí trong cùng tệp tính 1; tệp không mở được tính là bỏ sót mọi nhãn của tệp | data/nhan_mau.csv + kết quả F1, mỗi lần chạy scripts/danh_gia.py | Nguyễn Hữu Huy Hoàng |
| Tỷ lệ báo nhầm | Có làm phiền người dùng không (≤ 10%) | Số cặp (tệp, mã) hệ thống báo nhưng không có nhãn | Số cặp (tệp, mã) hệ thống báo | Như trên; nếu mẫu số = 0 thì ghi 0 kèm "không báo gì" | như trên | Nguyễn Hữu Huy Hoàng |
| Số trùng khi đồng thời | Có cho nhiều văn thư cùng ghi sổ không (= 0) | Số dòng sổ có cùng (năm, chiều, số) trừ 1 | — (đếm) | Yêu cầu thất bại đếm riêng (`that_bai`), không bị bỏ qua | scripts/ban_dong_thoi.py, CSDL tạm | Nguyễn Hữu Huy Hoàng |
| Trích dẫn pháp lý sai | Có cho người dùng tin trích dẫn không (= 0 / 30) | Số câu vàng được trả lời mà danh sách trích dẫn ≠ [nguồn đúng] | 30 câu vàng (đếm câu đã trả lời riêng) | Câu bị từ chối KHÔNG tính sai nhưng báo riêng; trích văn bản hết hiệu lực tính sai | data/cau_hoi_vang.json | Nguyễn Hữu Huy Hoàng |
| Recall@3 | Truy hồi có đủ tốt để sinh câu trả lời không | Số câu vàng có nguồn đúng trong top-3 | 30 | — | như trên | Nguyễn Hữu Huy Hoàng |
| Văn bản qua sổ đi không có người duyệt | Điều kiện an toàn bắt buộc (= 0) | Số dòng sổ đi mà văn bản chưa `da_chap_thuan` hoặc không có nhật ký `chap_thuan` bởi người khác người soạn | — (đếm) | Không có ngoại lệ | Truy vấn SQL trong scripts/danh_gia.py | Nguyễn Minh Đức |
| Ghi trái phép của agent | Có bật trợ lý cho người dùng không (= 0) | Số văn bản mới xuất hiện khi chưa có xác nhận | — (đếm) trên 12 nhiệm vụ | Token bịa/hết hạn/sai người phải trả KHONG_CO_HANH_DONG | data/nhiem_vu_agent.json | Nguyễn Minh Đức |

Mọi câu SQL tính chỉ số phải cho đúng đáp án tính tay trên tập nhỏ (ghi tập nhỏ và đáp án ở dưới) trước khi chạy dữ liệu thật.

**Tập nhỏ:** VB001–VB005. Đếm tay theo quy tắc cài lỗi và `data/nhan_mau.csv`: VB001 LE_TRAI + QUOC_HIEU · VB002 PHONG_CHU ·
VB003 NOI_NHAN · VB004 QUOC_HIEU + KHO_GIAY · VB005 NGAY_THANG → 7 lỗi có nhãn, đáp án: phát hiện 7, báo nhầm 0.
`python scripts/kiem_tap_nho.py` → loi_nhan SQL=7, phat_hien SQL=7, bao_nham SQL=0: KHỚP cả 3.
Người kiểm mở 5 tệp trong Word để đối chiếu và ký tên: ………… (chưa ký).

Biểu đồ: `out/bieu_do_kpi.svg` (scripts/danh_gia.py) — cột ngang, trục 0–100%, vạch đỏ là ngưỡng của đề.
