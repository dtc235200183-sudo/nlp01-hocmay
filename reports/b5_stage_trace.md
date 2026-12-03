# Minh họa pipeline tiền xử lý (bộ tách từ: pyvi)

## Ví dụ 1

| Giai đoạn | Kết quả |
|---|---|
| Văn bản gốc | Không ký hợp đồng điện tử được, báo lỗi nhận dạng khuôn mặt |
| G1 Che PII | Không ký hợp đồng điện tử được, báo lỗi nhận dạng khuôn mặt |
| G2 Unicode + dấu thanh + chữ thường | không ký hợp đồng điện tử được, báo lỗi nhận dạng khuôn mặt |
| G3 Làm sạch nhiễu | không ký hợp đồng điện tử được báo lỗi nhận dạng khuôn mặt |
| G4 Chuẩn hóa teencode | không ký hợp đồng điện tử được báo lỗi nhận dạng khuôn mặt |
| G5 Tách từ | không ký hợp_đồng điện_tử được báo lỗi nhận_dạng khuôn_mặt |
| G6 Gộp phủ định | không_ký hợp_đồng điện_tử được báo lỗi nhận_dạng khuôn_mặt |
| G7 Bỏ từ dừng | không_ký hợp_đồng điện_tử được báo lỗi nhận_dạng khuôn_mặt |

## Ví dụ 2

| Giai đoạn | Kết quả |
|---|---|
| Văn bản gốc | Ép cập nhật hoài mệt thật luôn á. Nếu bản cập nhật không quá quan trọng thì nên để người dùng tự quyết định có lên hay không. Chứ bắt cập nhật hoài phiền lắm. |
| G1 Che PII | Ép cập nhật hoài mệt thật luôn á. Nếu bản cập nhật không quá quan trọng thì nên để người dùng tự quyết định có lên hay không. Chứ bắt cập nhật hoài phiền lắm. |
| G2 Unicode + dấu thanh + chữ thường | ép cập nhật hoài mệt thật luôn á. nếu bản cập nhật không quá quan trọng thì nên để người dùng tự quyết định có lên hay không. chứ bắt cập nhật hoài phiền lắm. |
| G3 Làm sạch nhiễu | ép cập nhật hoài mệt thật luôn á nếu bản cập nhật không quá quan trọng thì nên để người dùng tự quyết định có lên hay không chứ bắt cập nhật hoài phiền lắm |
| G4 Chuẩn hóa teencode | ép cập nhật hoài mệt thật luôn á nếu bản cập nhật không quá quan trọng thì nên để người dùng tự quyết định có lên hay không chứ bắt cập nhật hoài phiền lắm |
| G5 Tách từ | ép cập_nhật hoài mệt thật luôn á nếu bản cập_nhật không quá quan_trọng thì nên để người dùng tự_quyết_định có lên hay không chứ bắt cập_nhật hoài phiền lắm |
| G6 Gộp phủ định | ép cập_nhật hoài mệt thật luôn á nếu bản cập_nhật không_quá quan_trọng thì nên để người dùng tự_quyết_định có lên hay không chứ bắt cập_nhật hoài phiền lắm |
| G7 Bỏ từ dừng | ép cập_nhật hoài mệt thật á bản cập_nhật không_quá quan_trọng dùng tự_quyết_định có không chứ bắt cập_nhật hoài phiền lắm |

## Ví dụ 3

| Giai đoạn | Kết quả |
|---|---|
| Văn bản gốc | Lừa Đảo Vẫn Chưa có 4G+ như Vinaphone thì làm gì có 5G mà tung ra Mua data 5G chứ . |
| G1 Che PII | Lừa Đảo Vẫn Chưa có 4G+ như Vinaphone thì làm gì có 5G mà tung ra Mua data 5G chứ . |
| G2 Unicode + dấu thanh + chữ thường | lừa đảo vẫn chưa có 4g+ như vinaphone thì làm gì có 5g mà tung ra mua data 5g chứ . |
| G3 Làm sạch nhiễu | lừa đảo vẫn chưa có 4g như vinaphone thì làm gì có 5g mà tung ra mua data 5g chứ |
| G4 Chuẩn hóa teencode | lừa đảo vẫn chưa có 4g như vinaphone thì làm gì có 5g mà tung ra mua data 5g chứ |
| G5 Tách từ | lừa_đảo vẫn chưa có 4g như vinaphone thì làm gì có 5g mà tung ra mua data 5g chứ |
| G6 Gộp phủ định | lừa_đảo vẫn chưa_có 4g như vinaphone thì làm gì có 5g mà tung ra mua data 5g chứ |
| G7 Bỏ từ dừng | lừa_đảo chưa_có 4g làm gì có 5g tung mua data 5g chứ |
