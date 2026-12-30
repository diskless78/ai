# Chi tiết từng bước

## Tiêu chí cắt đoạn

Mục tiêu: **mỗi đoạn nói trọn một ý, đọc riêng vẫn hiểu.**

| Tiêu chí | Cách làm | Vì sao |
|---|---|---|
| Theo cấu trúc | Cắt theo đề mục trước, rồi theo đoạn văn | Người viết đã chia ý sẵn |
| Độ dài | Khoảng 300-500 token | Dài quá thì lẫn nhiều ý, ngắn quá thì thiếu ngữ cảnh |
| Ranh giới | Không cắt giữa câu | Câu cụt làm sai nghĩa |
| Chồng lấn | Khoảng 50 token giữa hai đoạn liền nhau trong cùng mục | Ý nằm ở chỗ nối không bị mất |
| Ngữ cảnh | Gắn `Tên bài > Tên mục` vào đầu đoạn | Biết "ông", "triều đại này" là ai |
| Loại bỏ | Mục tham khảo, chú thích, liên kết ngoài | Không có nội dung trả lời |

Mục ngắn thì giữ nguyên thành một đoạn. Các con số chỉ là điểm bắt đầu, sẽ chỉnh sau khi đo.

## Model và công cụ

| Việc | Dùng gì | Có phải model AI không |
|---|---|---|
| Cắt đoạn | Code Python (`chunking.py`), mượn tokenizer của `bge-m3` để đếm token | Không |
| Tạo vector | `BAAI/bge-m3` (`embedding.py`) | Có, model embedding |
| Lưu và tìm vector | Milvus | Không, là database |
| Viết câu trả lời | `qwen4` | Có, LLM |

## Các bước

### Bước 0: Chuẩn bị
- **Làm:** khai báo thư viện, tạo `.env`, viết `config.py`.
- **Kết quả:** cài được thư viện, đọc được cấu hình, `.env` không lên git.

### Bước 1: Tải dữ liệu
- **Làm:** ghi danh sách bài vào `sources.yaml`, gọi API Wikipedia tải bài Nhà Lý và Nhà Trần. Lấy bản HTML rồi chuyển sang chữ để giữ được bảng (mỗi dòng bảng thành một dòng chữ kèm tên cột).
- **Kết quả:** mỗi bài một file trong `data/raw/`, có tên bài, thời kỳ, link, ngày tải.

### Bước 2: Cắt đoạn
- **Làm:** làm sạch (bỏ cả mục "Thế phả" vì sơ đồ phả hệ chuyển sang chữ bị vô nghĩa) và cắt theo tiêu chí ở trên. Không cắt giữa một dòng bảng.
- **Kiểm tra:** in số đoạn, độ dài, đọc thử vài đoạn.

### Bước 3: Tạo vector và nạp Milvus
- **Làm:** `bge-m3` đổi mỗi đoạn thành vector 1024 số, lưu vào database `history_vn`, collection `vn_history` kèm tên bài, mục, thời kỳ, link. Gọi qua REST API của ingress nên không cần port-forward, dùng user `history_app` chứ không dùng root.
- **Kiểm tra:** xem trên Attu, chạy lại không bị trùng.

### Bước 4: Tìm kiếm (chưa dùng LLM)
- **Làm:** câu hỏi → vector → Milvus trả 5 đoạn gần nhất.
- **Kiểm tra:** 5 câu thử, đoạn đúng có nằm trong kết quả không.

### Bước 5: Nối LLM
- **Làm:** ghép 5 đoạn và câu hỏi vào prompt, gửi `qwen4`.
- **Kiểm tra:** trả lời có ghi nguồn, hỏi ngoài phạm vi thì nói không tìm thấy.

### Bước 6: Đo chất lượng
- **Làm:** viết 20-30 câu hỏi kèm đoạn đúng, chạy tự động.
- **Kết quả:** điểm tìm đúng và trả lời đúng. Kém thì chỉnh cách cắt đoạn trước.

### Cải thiện sau bước 7: hybrid search
- **Vấn đề:** tìm theo ý nghĩa hay hụt tên riêng, ví dụ "Hịch tướng sĩ".
- **Làm:** tìm song song theo vector (ý nghĩa) và BM25 (từ khóa), gộp thứ hạng bằng RRF, lấy 10 đoạn. Kết quả ở `eval/results-search.md`.

### Bước 7: Nạp đủ dữ liệu
- **Làm:** nạp 15 bài, đo lại.
- **Kiểm tra:** điểm có giảm khi dữ liệu nhiều hơn không.

### Bước 8: Web chat
- **Làm:** giao diện Streamlit có ô nhập câu hỏi, câu trả lời, link nguồn, mật khẩu đăng nhập.
- **Kết quả:** chat được trên máy của bạn.

### Bước 9: Build image
- **Làm:** viết `Dockerfile`, build trên `10.250.80.10`, push lên Harbor.
- **Cần chuẩn bị:** tài khoản push lên Harbor (nên dùng robot account).

### Bước 10: Deploy
- **Làm:** viết `chat.yaml`, deploy vào namespace `group-milvus`, tạo ingress.
- **Cần chuẩn bị:** bản ghi DNS.
- **Kết quả:** mở domain, đăng nhập, chat được.
