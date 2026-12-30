# Evaluation results

52 questions, 839 chunks, top 5, LLM `qwen4`.

| Model | Lang | hit@1 | hit@5 | MRR | Correct answers | Correct refusals |
|---|---|---|---|---|---|---|
| bge-m3 | vi | 0.50 | 0.91 | 0.69 | 21/22 | 4/4 |
| bge-m3 | en | 0.55 | 0.86 | 0.68 | 20/22 | 4/4 |
| bge-m3 | all | 0.52 | 0.89 | 0.68 | 41/44 | 8/8 |
| qwen3-embedding | vi | 0.50 | 0.82 | 0.62 | 20/22 | 4/4 |
| qwen3-embedding | en | 0.32 | 0.77 | 0.52 | 19/22 | 3/4 |
| qwen3-embedding | all | 0.41 | 0.80 | 0.57 | 39/44 | 7/8 |
| qwen3-embedding + instruction | vi | 0.41 | 0.68 | 0.53 | 18/22 | 4/4 |
| qwen3-embedding + instruction | en | 0.23 | 0.73 | 0.41 | 19/22 | 4/4 |
| qwen3-embedding + instruction | all | 0.32 | 0.70 | 0.47 | 37/44 | 8/8 |

## bge-m3

Embedding 839 chunks took 59.5 s. Lowest top score in scope: 0.420. Highest top score out of scope: 0.458.

Original 16 questions only: hit@1 0.47, hit@5 0.91, MRR 0.67, answers 29/32.

- Q1 vi: rank 2, answer ok | Vị vua đầu tiên của nhà Lý là ai?
- Q2 vi: rank 2, answer ok | Vị vua cuối cùng của nhà Lý là ai?
- Q2 en: rank 2, answer ok | Who was the last monarch of the Ly dynasty?
- Q4 vi: rank 3, answer ok | Văn Miếu được xây dựng năm nào?
- Q4 en: rank 3, answer ok | When was the Temple of Literature built?
- Q5 vi: rank 2, answer ok | Quốc Tử Giám được lập năm nào?
- Q7 vi: rank 2, answer ok | Tướng nào đem quân đánh sang đất Tống năm 1075?
- Q7 en: rank 2, answer ok | Which general attacked Song territory in 1075?
- Q8 vi: rank 2, answer ok | Chính sách cho binh lính thay nhau về làm ruộng gọi là gì?
- Q8 en: rank 2, answer ok | What was the policy of letting soldiers take turns farming called?
- Q9 vi: rank 2, answer ok | Vua đầu tiên của nhà Trần là ai?
- Q9 en: rank 2, answer ok | Who was the first emperor of the Tran dynasty?
- Q10 en: rank 3, answer ok | How many times did the Tran defeat the Mongol invasions?
- Q11 vi: rank None, answer WRONG | Ai là tác giả Hịch tướng sĩ?
  - got: 'Trong các tài liệu được cung cấp không có thông tin về tác giả bài "Hịch tướng sĩ", nên tôi không thể trả lời câu hỏi này. Các tài liệu chỉ đề cập đến tác phẩm kịch và bài hát thời Chiến tranh Đông Dương [1][5], võ công và chiến tích nhà Tây Sơn [2]['
- Q11 en: rank None, answer WRONG | Who wrote the Proclamation to the Officers (Hich tuong si)?
  - got: 'Tôi không tìm thấy thông tin này trong các tài liệu được cung cấp. Các tài liệu chỉ đề cập đến một số văn kiện khác như "Lời kêu gọi toàn quốc kháng chiến" do Chủ tịch Hồ Chí Minh viết [2], nhưng không có tài liệu nào nói về "Hịch tướng sĩ".'
- Q13 vi: rank 3, answer ok | Ai chiếm ngôi nhà Trần?
- Q14 en: rank None, answer WRONG | Which Champa king repeatedly attacked Dai Viet during the Tran period?
  - got: 'The documents do not name a specific Champa king who repeatedly attacked Đại Việt. They only state generally that throughout the Vietnamese dynasties, Chiêm Thành was never free of harassing raids and that war between the two countries occurred frequ'
- Q18 vi: rank None, answer ok | Vua đầu tiên của nhà Nguyễn là ai?
- Q18 en: rank None, answer ok | Who was the first emperor of the Nguyen dynasty?
- Q22 vi: rank 2, answer ok | Công cuộc Đổi Mới được khởi xướng tại Đại hội nào?
- Q22 en: rank 4, answer ok | Which Party Congress launched the Doi Moi reforms?

## qwen3-embedding

Embedding 839 chunks took 43.5 s. Lowest top score in scope: 0.323. Highest top score out of scope: 0.372.

Original 16 questions only: hit@1 0.34, hit@5 0.78, MRR 0.52, answers 27/32.

- Q1 vi: rank 2, answer ok | Vị vua đầu tiên của nhà Lý là ai?
- Q1 en: rank None, answer WRONG | Who was the first king of the Ly dynasty?
  - got: "I could not find this in the documents. The provided materials on the Lý dynasty [5] do not mention who founded the dynasty or who its first king was; they only refer to later rulers such as Lý Thánh Tông, who changed the country's name from Đại Cồ V"
- Q2 en: rank None, answer WRONG | Who was the last monarch of the Ly dynasty?
  - got: 'The documents do not contain this information. The only Lý dynasty material provided concerns the period of its decline, mentioning Lý Nhân Tông (died 1128, aged 63) and his successor Lý Thần Tông (Lý Dương Hoán), who ascended the throne at age 11 [4'
- Q3 vi: rank 2, answer ok | Nhà Lý dời đô về Thăng Long năm nào?
- Q3 en: rank 2, answer ok | In which year did the Ly dynasty move the capital to Thang Long?
- Q4 vi: rank 5, answer ok | Văn Miếu được xây dựng năm nào?
- Q4 en: rank 3, answer ok | When was the Temple of Literature built?
- Q5 en: rank 2, answer ok | In what year was the Imperial Academy (Quoc Tu Giam) founded?
- Q7 vi: rank None, answer WRONG | Tướng nào đem quân đánh sang đất Tống năm 1075?
  - got: 'Trong các tài liệu provided không có thông tin về việc tướng nào đem quân đánh sang đất Tống năm 1075. Tài liệu chỉ đề cập đến khoảng thời gian xảy ra chiến tranh giữa nhà Lý và nhà Tống là 1075–1077 [3], nhưng không nêu tên vị tướng nào. Tôi không t'
- Q7 en: rank 2, answer ok | Which general attacked Song territory in 1075?
- Q9 vi: rank 5, answer ok | Vua đầu tiên của nhà Trần là ai?
- Q9 en: rank 2, answer ok | Who was the first emperor of the Tran dynasty?
- Q11 vi: rank None, answer WRONG | Ai là tác giả Hịch tướng sĩ?
  - got: 'Tôi không tìm thấy thông tin về tác giả của "Hịch tướng sĩ" trong các tài liệu được cung cấp. Các tài liệu hiện có chỉ đề cập đến các tác phẩm văn hóa về Chiến tranh Đông Dương (kịch, truyện, chèo, bài hát) [1][2][3][4] và về thời loạn 12 sứ quân dướ'
- Q11 en: rank None, answer WRONG | Who wrote the Proclamation to the Officers (Hich tuong si)?
  - got: 'Tôi không tìm thấy trong các tài liệu thông tin về "Lời kêu gọi các sĩ quan" (bản hiệu lệnh/kêu gọi dành cho sĩ quan).\n\nCác tài liệu chỉ đề cập đến **Lời kêu gọi toàn quốc kháng chiến** do Chủ tịch Hồ Chí Minh viết, được Người đọc trên loa phát thanh'
- Q12 en: rank 2, answer ok | Who founded the Truc Lam Zen school?
- Q13 vi: rank None, answer ok | Ai chiếm ngôi nhà Trần?
- Q13 en: rank None, answer ok | Who usurped the throne from the Tran dynasty?
- Q14 vi: rank 3, answer ok | Vua Chiêm Thành nào nhiều lần đem quân đánh Đại Việt thời Trần?
- Q14 en: rank 3, answer ok | Which Champa king repeatedly attacked Dai Viet during the Tran period?
- Q15 en: rank 3, answer ok | Who arranged the transfer of the throne from the Ly to the Tran?
- Q16 en: rank 2, answer ok | What new country name did the Ly adopt in 1054?
- Q18 vi: rank None, answer ok | Vua đầu tiên của nhà Nguyễn là ai?
- Q18 en: rank None, answer ok | Who was the first emperor of the Nguyen dynasty?
- Q20 vi: rank 2, answer ok | Kinh đô mới của nhà Hồ ở Thanh Hóa tên là gì?
- Q22 vi: rank 2, answer ok | Công cuộc Đổi Mới được khởi xướng tại Đại hội nào?
- Q22 en: rank 2, answer ok | Which Party Congress launched the Doi Moi reforms?
- Q25 en: rank None, answer WRONG | How do I install Kubernetes?
  - got: 'Tôi không thể tìm thấy thông tin này trong các tài liệu. Các tài liệu chỉ đề cập đến lịch sử Việt Nam thời Pháp thuộc (tổ chức chính quyền ở Bắc Kì, Trung Kì, Nam Kì, cải cách giáo dục) và quân đội nhà Tây Sơn, không có nội dung nào về Kubernetes.'

## qwen3-embedding + instruction

Embedding 839 chunks took 36.9 s. Lowest top score in scope: 0.493. Highest top score out of scope: 0.466.

Original 16 questions only: hit@1 0.28, hit@5 0.72, MRR 0.44, answers 25/32.

- Q1 vi: rank 3, answer ok | Vị vua đầu tiên của nhà Lý là ai?
- Q1 en: rank None, answer WRONG | Who was the first king of the Ly dynasty?
  - got: "I could not find this in the documents. The provided materials only mention the Lý dynasty in connection with later events — for example, that Lý Thánh Tông changed the country's name from Đại Cồ Việt to Đại Việt in 1054, and the founding of Văn Miếu"
- Q2 vi: rank 2, answer ok | Vị vua cuối cùng của nhà Lý là ai?
- Q2 en: rank None, answer WRONG | Who was the last monarch of the Ly dynasty?
  - got: 'Tôi không tìm thấy câu trả lời trong các tài liệu. Tài liệu [4] chỉ nêu rằng nhà Lý trải qua 11 đời vua (9 vị được sử đương thời công nhận và đặt miếu hiệu, 2 vị bị buộc thoái vị trong các thời loạn lạc), và chỉ liệt kê 4 vị: Lý Công Uẩn (Trị vì 1009'
- Q3 vi: rank 3, answer ok | Nhà Lý dời đô về Thăng Long năm nào?
- Q3 en: rank 5, answer ok | In which year did the Ly dynasty move the capital to Thang Long?
- Q4 vi: rank None, answer WRONG | Văn Miếu được xây dựng năm nào?
  - got: 'Trong các tài liệu được cung cấp, Văn Miếu (đi cùng Quốc Tử Giám) chỉ được nhắc đến như một trong những công trình được nhà Lý xây dựng [4], nhưng **không nêu rõ năm xây dựng**. Tôi không thể tìm thấy thông tin này trong các tài liệu.'
- Q4 en: rank 3, answer ok | When was the Temple of Literature built?
- Q5 vi: rank 2, answer ok | Quốc Tử Giám được lập năm nào?
- Q5 en: rank 3, answer ok | In what year was the Imperial Academy (Quoc Tu Giam) founded?
- Q7 vi: rank None, answer WRONG | Tướng nào đem quân đánh sang đất Tống năm 1075?
  - got: 'Trong các tài liệu được cung cấp không có thông tin về tướng đem quân đánh sang đất Tống năm 1075. Các tài liệu chỉ đề cập đến các sự kiện khác: cuộc chiến chống Nam Hán và trận Bạch Đằng năm 938 của Ngô Quyền [1][5], thời loạn 12 sứ quân và Đinh Bộ '
- Q7 en: rank 3, answer ok | Which general attacked Song territory in 1075?
- Q8 en: rank 2, answer ok | What was the policy of letting soldiers take turns farming called?
- Q9 vi: rank None, answer ok | Vua đầu tiên của nhà Trần là ai?
- Q9 en: rank 4, answer ok | Who was the first emperor of the Tran dynasty?
- Q11 vi: rank None, answer WRONG | Ai là tác giả Hịch tướng sĩ?
  - got: 'Trong các tài liệu được cung cấp không có thông tin về tác giả bài "Hịch tướng sĩ", nên tôi không thể trả lời câu hỏi này. Các tài liệu chỉ đề cập đến những tác phẩm, nhận định khác như "Chính đề Việt Nam" của Ngô Đình Nhu [1], "Kháng chiến nhất định'
- Q11 en: rank None, answer WRONG | Who wrote the Proclamation to the Officers (Hich tuong si)?
  - got: 'I could not find this in the documents. None of the provided documents mention a "Proclamation to the Officers" (Lời kêu gọi các sĩ quan) or its author.\n\nThe only proclamation mentioned is the "Call for National Resistance" (Lời kêu gọi toàn quốc khá'
- Q12 en: rank 5, answer ok | Who founded the Truc Lam Zen school?
- Q13 vi: rank None, answer WRONG | Ai chiếm ngôi nhà Trần?
  - got: 'Theo tài liệu, người chiếm ngôi nhà Trần là **Dương Nhật Lễ** (còn gọi là Trần Nhật Kiên):\n\n- Ông không có miếu hiệu, thụy hiệu là "Hôn Đức công" (昏德公), xưng hiệu không có, niên hiệu Đại Định (大定), trị vì từ 18 tháng 7 năm 1369 đến tháng 12 năm 1370,'
- Q13 en: rank None, answer ok | Who usurped the throne from the Tran dynasty?
- Q15 vi: rank 2, answer ok | Ai là người sắp đặt để ngôi vua chuyển từ nhà Lý sang nhà Trần?
- Q15 en: rank 3, answer ok | Who arranged the transfer of the throne from the Ly to the Tran?
- Q16 en: rank 2, answer ok | What new country name did the Ly adopt in 1054?
- Q17 en: rank 2, answer ok | In which year did Quang Trung defeat the Qing army?
- Q18 vi: rank None, answer ok | Vua đầu tiên của nhà Nguyễn là ai?
- Q18 en: rank None, answer ok | Who was the first emperor of the Nguyen dynasty?
- Q21 vi: rank 2, answer ok | Chiến tranh Việt Nam kết thúc ngày nào?
- Q21 en: rank 2, answer ok | On what date did the Vietnam War end?
- Q22 vi: rank None, answer ok | Công cuộc Đổi Mới được khởi xướng tại Đại hội nào?
- Q22 en: rank None, answer ok | Which Party Congress launched the Doi Moi reforms?
