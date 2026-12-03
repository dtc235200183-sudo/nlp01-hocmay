# Đánh giá mô hình – Bước 7

- Mô hình tốt nhất (theo CV): **Linear SVC**
- Tập test: 1,886 review | Macro F1 = **0.8286** | Accuracy = **0.8452**
- Ma trận nhầm lẫn: Tiêu cực đúng 1090, Tiêu cực→Tích cực 87, Tích cực→Tiêu cực 205, Tích cực đúng 504
- Số câu đoán sai: 292 (xem b7_error_analysis.csv)

## Báo cáo phân loại

|              |   precision |   recall |   f1-score |   support |
|:-------------|------------:|---------:|-----------:|----------:|
| Tiêu cực     |      0.8417 |   0.9261 |     0.8819 | 1177      |
| Tích cực     |      0.8528 |   0.7109 |     0.7754 |  709      |
| accuracy     |      0.8452 |   0.8452 |     0.8452 |    0.8452 |
| macro avg    |      0.8472 |   0.8185 |     0.8286 | 1886      |
| weighted avg |      0.8459 |   0.8452 |     0.8418 | 1886      |


## Tỉ lệ lỗi theo app

| app_name    |   so_review |   ti_le_loi_% |
|:------------|------------:|--------------:|
| Hi FPT      |         449 |          16.5 |
| My MobiFone |         422 |          18   |
| My VNPT     |         445 |          13.7 |
| My Viettel  |         351 |          18.8 |
| Saymee      |         219 |           6.8 |


## Tỉ lệ lỗi theo độ dài câu

| nhom_do_dai   |   so_review |   ti_le_loi_% |
|:--------------|------------:|--------------:|
| 1–3 từ        |         443 |          14.2 |
| 4–10 từ       |         744 |          19   |
| 11–30 từ      |         584 |          13.9 |
| > 30 từ       |         115 |           6.1 |


## Tỉ lệ lỗi theo số sao

|   rating |   so_review |   ti_le_loi_% |
|---------:|------------:|--------------:|
|        1 |         687 |           4.8 |
|        2 |         490 |          11   |
|        4 |         307 |          47.9 |
|        5 |         402 |          14.4 |


## 10 câu sai mà mô hình tự tin nhất

| app_name    |   rating | thuc_te   | du_doan   |   tu_tin | text                                                                                                                                            |
|:------------|---------:|:----------|:----------|---------:|:------------------------------------------------------------------------------------------------------------------------------------------------|
| My Viettel  |        5 | Tích cực  | Tiêu cực  |    2.122 | Viettel quá tệ                                                                                                                                  |
| My VNPT     |        5 | Tích cực  | Tiêu cực  |    1.849 | app tệ nha, mua gói cước rồi nó để chữ thành công mà xem cái j cũng ko đc với lại đăng ký lại thì vẫn trừ tiền mà cũng ko xem đc luôn 😠         |
| My MobiFone |        4 | Tích cực  | Tiêu cực  |    1.824 | cắt dịch vụ vietlot sms mà không thông báo làm khách hàng rối                                                                                   |
| My MobiFone |        5 | Tích cực  | Tiêu cực  |    1.757 | app ko cho mấy thằng bị ngố nhé ,ko đk data mà bật 4g 5g thì auto trừ tiền là đúng, vina với viettel khác gì nhau đâu mà chê lắm thế            |
| My MobiFone |        5 | Tích cực  | Tiêu cực  |    1.672 | vào ko duoc..qua te                                                                                                                             |
| My VNPT     |        4 | Tích cực  | Tiêu cực  |    1.628 | Mạng chán                                                                                                                                       |
| My Viettel  |        5 | Tích cực  | Tiêu cực  |    1.61  | Đã xác thực xong lại bắt người ta xắt thực lần thứ hai nữa chịu 🐻                                                                               |
| My VNPT     |        4 | Tích cực  | Tiêu cực  |    1.607 | Dmm dk mạng 30p đéo nhắn tin trả lời vừa đk gói khác thì trừ tiền luôn chúng m làm ăn thất đức nó vừa thôi                                      |
| My VNPT     |        4 | Tích cực  | Tiêu cực  |    1.545 | Không sử dụng mật khẩu để đăng nhập dc à. Cứ lúc nào cũng otp hoặc mạng bất tiện quá vì xài cục phát chứ k trực tiếp qua đt theo dõi k dc. Chán |
| Hi FPT      |        4 | Tích cực  | Tiêu cực  |    1.53  | Mạng kém wifi yếu                                                                                                                               |


## Review 3★ (không dùng để huấn luyện) được mô hình xếp vào

| du_doan   |    % |
|:----------|-----:|
| Tiêu cực  | 76.8 |
| Tích cực  | 23.2 |


## LDA – chủ đề trong review tiêu cực

|   chu_de |   so_review | tu_khoa                                                                                    | ten_chu_de_(nhom_tu_dat)   |
|---------:|------------:|:-------------------------------------------------------------------------------------------|:---------------------------|
|        1 |        1206 | mạng, quá, tệ, giật, rất, yếu, kém, chậm, nhà, chán, dùng, nhiều                           |                            |
|        2 |         945 | đổi, sim, xác_thực, làm, thông_tin, bắt, điện_thoại, máy, điểm, khác, cập_nhật, phải       |                            |
|        3 |         967 | gói, mạng, cước, đăng_ký, ngày, tháng, tiền, dùng, hết, data, hủy, 4g                      |                            |
|        4 |         745 | gọi, khách_hàng, tổng_đài, nhân_viên, hỗ_trợ, sim, báo, chăm_sóc, dịch_vụ, tệ, làm, làm_ăn |                            |
|        5 |         760 | tiền, trừ, nạp, toktien, gói, mạng, bị, hết, tài_khoản, mất, đăng_kí, gia_hạn              |                            |
|        6 |        1259 | lỗi, đăng_nhập, cập_nhật, bị, lần, cứ, không_được, báo, otp, mới, rất, mã                  |                            |


## Việc nhóm cần làm

- Mở b7_error_analysis.csv, đọc ~50 câu đầu, điền cột `loai_loi` (mỉa mai / nhãn sai so với nội dung / vừa khen vừa chê / quá ngắn / teencode lạ...).
- Đặt tên cho 6 chủ đề LDA dựa trên từ khóa (vd: 'Đăng ký – hủy gói cước', 'Lỗi đăng nhập/OTP').