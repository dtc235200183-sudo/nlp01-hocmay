# Kiểm tra nhãn bằng tay – Bước 8

- Đã gán nhãn: **265/300** câu (bỏ trống 35 câu không xác định được)
- Nhãn số sao SAI so với người đọc: **46 câu = 17.4%**

## So sánh

| so_sanh                               |   accuracy |   macro_f1 |
|:--------------------------------------|-----------:|-----------:|
| Nhãn số sao  vs  Nhãn người           |     0.8264 |     0.8138 |
| Mô hình  vs  Nhãn số sao              |     0.8302 |     0.8216 |
| Mô hình  vs  Nhãn người (điểm 'thật') |     0.9358 |     0.9247 |


## Tỉ lệ nhãn số sao sai theo từng mức sao

|   rating |   ti_le_nhan_so_sao_sai_% |
|---------:|--------------------------:|
|        1 |                       0   |
|        2 |                       1.4 |
|        4 |                      71.4 |
|        5 |                       7.8 |


Chi tiết các câu nhãn số sao sai: tables/b8_star_label_errors.csv