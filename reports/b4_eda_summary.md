# Tóm tắt EDA – Bước 4

- Tổng số review 2 lớp: **9,451**; phân bố: {'Tiêu cực': 5889, 'Tích cực': 3562}
- Tỉ lệ lớp lớn / lớp nhỏ: **1.65**
- Khoảng thời gian: 2020-06-29 → 2026-11-20
- Độ dài trung bình: Tiêu cực 22.2 từ, Tích cực 11.6 từ (gấp **1.91** lần)
- Review rất ngắn (≤ 3 từ): **13.5%**
- Lượt 'hữu ích' trung bình: {'Tiêu cực': {'mean': 1.23, 'median': 0.0, 'max': 91}, 'Tích cực': {'mean': 1.21, 'median': 0.0, 'max': 910}}

## Phân bố số sao

|   rating |   App Store |   Google Play |   Tổng |   Tỉ lệ (%) |
|---------:|------------:|--------------:|-------:|------------:|
|        1 |         822 |          2688 |   3510 |        30   |
|        2 |          49 |          2330 |   2379 |        20.3 |
|        3 |          55 |          2208 |   2263 |        19.3 |
|        4 |          31 |          1601 |   1632 |        13.9 |
|        5 |         568 |          1362 |   1930 |        16.5 |


## Nhãn theo app

| app_name    |   Tiêu cực |   Tích cực |   Tiêu cực (%) |   Tích cực (%) |   Tổng |
|:------------|-----------:|-----------:|---------------:|---------------:|-------:|
| Hi FPT      |       1330 |        859 |           60.8 |           39.2 |   2189 |
| My MobiFone |       1322 |        659 |           66.7 |           33.3 |   1981 |
| My VNPT     |       1605 |        670 |           70.5 |           29.5 |   2275 |
| My Viettel  |       1178 |        721 |           62   |           38   |   1899 |
| Saymee      |        454 |        653 |           41   |           59   |   1107 |


## Độ dài theo app × nhãn (số từ)

|                             |   count |   mean |   std |   median |   min |   max |   mean_chars |
|:----------------------------|--------:|-------:|------:|---------:|------:|------:|-------------:|
| ('Hi FPT', 'Tiêu cực')      |    1330 |   21.3 |  22.2 |       15 |     1 |   332 |         92.1 |
| ('Hi FPT', 'Tích cực')      |     859 |   12.7 |  14.3 |        8 |     1 |   181 |         56.2 |
| ('My MobiFone', 'Tiêu cực') |    1322 |   22.8 |  21.5 |       16 |     1 |   146 |         98   |
| ('My MobiFone', 'Tích cực') |     659 |   12.5 |  13.5 |        8 |     1 |   112 |         54.4 |
| ('My VNPT', 'Tiêu cực')     |    1605 |   24.3 |  23   |       18 |     1 |   230 |        104.6 |
| ('My VNPT', 'Tích cực')     |     670 |   14   |  16.4 |        9 |     1 |   125 |         61   |
| ('My Viettel', 'Tiêu cực')  |    1178 |   21   |  19.9 |       15 |     1 |   117 |         90.1 |
| ('My Viettel', 'Tích cực')  |     721 |   12.3 |  15.8 |        7 |     1 |   116 |         53.1 |
| ('Saymee', 'Tiêu cực')      |     454 |   19.4 |  19   |       14 |     1 |   119 |         81.1 |
| ('Saymee', 'Tích cực')      |     653 |    5.9 |   6.8 |        4 |     1 |    89 |         25.5 |


## Gợi ý nhận xét (tự kiểm tra lại với biểu đồ trước khi viết)

- Nếu tỉ lệ lệch > 1.5: cần `class_weight='balanced'` và dùng Macro F1 thay vì chỉ Accuracy.
- Review tiêu cực thường dài hơn: người dùng mô tả sự cố (trừ tiền, mất sóng, không đăng nhập...). Review tích cực ngắn, nhiều câu chỉ 1–3 từ ('tốt', 'ok').
- Lưu ý: Google Play được thu thập phân tầng theo số sao -> tỉ lệ nhãn KHÔNG đại diện cho tỉ lệ thật trên store; App Store lấy 500 review mới nhất -> gần với thực tế hơn.
- So sánh giữa các app: app nào tỉ lệ tiêu cực cao hơn? Đọc vài review để tìm nguyên nhân.
- ⚠ Biểu đồ theo tháng: Google Play lấy 600 review MỚI NHẤT mỗi mức sao. 1–2★ có rất nhiều review nên 600 review mới nhất dồn vào vài tháng gần đây; 4–5★ ít hơn nên trải dài nhiều năm. => Đỉnh tiêu cực ở các tháng gần nhất PHẦN LỚN do cách lấy mẫu, không được kết luận là 'có sự cố' nếu chưa đọc nội dung review của tháng đó.