# Evaluation results

40 questions, 112 chunks, top 5, LLM `qwen4`.

| Model | Lang | hit@1 | hit@5 | MRR | Correct answers | Correct refusals |
|---|---|---|---|---|---|---|
| bge-m3 | vi | 0.69 | 1.00 | 0.83 | 16/16 | 4/4 |
| bge-m3 | en | 0.62 | 0.94 | 0.77 | 16/16 | 4/4 |
| bge-m3 | all | 0.66 | 0.97 | 0.80 | 32/32 | 8/8 |
| qwen3-embedding | vi | 0.56 | 0.94 | 0.71 | 16/16 | 4/4 |
| qwen3-embedding | en | 0.31 | 0.81 | 0.53 | 16/16 | 4/4 |
| qwen3-embedding | all | 0.44 | 0.88 | 0.62 | 32/32 | 8/8 |
| qwen3-embedding + instruction | vi | 0.50 | 0.94 | 0.64 | 15/16 | 4/4 |
| qwen3-embedding + instruction | en | 0.38 | 0.88 | 0.54 | 15/16 | 4/4 |
| qwen3-embedding + instruction | all | 0.44 | 0.91 | 0.59 | 30/32 | 8/8 |

## bge-m3

Embedding 112 chunks took 13.8 s. Lowest top score in scope: 0.377. Highest top score out of scope: 0.546.

- Q1 vi: rank 2, answer ok | Vị vua đầu tiên của nhà Lý là ai?
- Q2 vi: rank 2, answer ok | Vị vua cuối cùng của nhà Lý là ai?
- Q2 en: rank 2, answer ok | Who was the last monarch of the Ly dynasty?
- Q4 en: rank 2, answer ok | When was the Temple of Literature built?
- Q9 vi: rank 2, answer ok | Vua đầu tiên của nhà Trần là ai?
- Q9 en: rank 2, answer ok | Who was the first emperor of the Tran dynasty?
- Q10 en: rank 2, answer ok | How many times did the Tran defeat the Mongol invasions?
- Q11 vi: rank 2, answer ok | Ai là tác giả Hịch tướng sĩ?
- Q11 en: rank None, answer ok | Who wrote the Proclamation to the Officers (Hich tuong si)?
- Q13 vi: rank 3, answer ok | Ai chiếm ngôi nhà Trần?
- Q14 en: rank 3, answer ok | Which Champa king repeatedly attacked Dai Viet during the Tran period?

## qwen3-embedding

Embedding 112 chunks took 4.8 s. Lowest top score in scope: 0.297. Highest top score out of scope: 0.516.

- Q1 vi: rank 2, answer ok | Vị vua đầu tiên của nhà Lý là ai?
- Q1 en: rank None, answer ok | Who was the first king of the Ly dynasty?
- Q2 en: rank 5, answer ok | Who was the last monarch of the Ly dynasty?
- Q3 vi: rank 2, answer ok | Nhà Lý dời đô về Thăng Long năm nào?
- Q3 en: rank 2, answer ok | In which year did the Ly dynasty move the capital to Thang Long?
- Q4 en: rank 2, answer ok | When was the Temple of Literature built?
- Q7 vi: rank 5, answer ok | Tướng nào đem quân đánh sang đất Tống năm 1075?
- Q9 vi: rank 5, answer ok | Vua đầu tiên của nhà Trần là ai?
- Q9 en: rank 2, answer ok | Who was the first emperor of the Tran dynasty?
- Q11 vi: rank 2, answer ok | Ai là tác giả Hịch tướng sĩ?
- Q11 en: rank None, answer ok | Who wrote the Proclamation to the Officers (Hich tuong si)?
- Q12 en: rank 2, answer ok | Who founded the Truc Lam Zen school?
- Q13 vi: rank None, answer ok | Ai chiếm ngôi nhà Trần?
- Q13 en: rank None, answer ok | Who usurped the throne from the Tran dynasty?
- Q14 vi: rank 2, answer ok | Vua Chiêm Thành nào nhiều lần đem quân đánh Đại Việt thời Trần?
- Q14 en: rank 2, answer ok | Which Champa king repeatedly attacked Dai Viet during the Tran period?
- Q15 en: rank 3, answer ok | Who arranged the transfer of the throne from the Ly to the Tran?
- Q16 en: rank 2, answer ok | What new country name did the Ly adopt in 1054?

## qwen3-embedding + instruction

Embedding 112 chunks took 4.7 s. Lowest top score in scope: 0.435. Highest top score out of scope: 0.595.

- Q1 vi: rank 3, answer ok | Vị vua đầu tiên của nhà Lý là ai?
- Q1 en: rank 5, answer ok | Who was the first king of the Ly dynasty?
- Q2 vi: rank 2, answer ok | Vị vua cuối cùng của nhà Lý là ai?
- Q2 en: rank 5, answer ok | Who was the last monarch of the Ly dynasty?
- Q3 vi: rank 3, answer ok | Nhà Lý dời đô về Thăng Long năm nào?
- Q3 en: rank 4, answer ok | In which year did the Ly dynasty move the capital to Thang Long?
- Q4 vi: rank 3, answer ok | Văn Miếu được xây dựng năm nào?
- Q4 en: rank 2, answer ok | When was the Temple of Literature built?
- Q7 vi: rank 3, answer ok | Tướng nào đem quân đánh sang đất Tống năm 1075?
- Q7 en: rank 2, answer ok | Which general attacked Song territory in 1075?
- Q9 vi: rank 5, answer ok | Vua đầu tiên của nhà Trần là ai?
- Q9 en: rank 4, answer ok | Who was the first emperor of the Tran dynasty?
- Q11 vi: rank 5, answer ok | Ai là tác giả Hịch tướng sĩ?
- Q11 en: rank None, answer WRONG | Who wrote the Proclamation to the Officers (Hich tuong si)?
  - got: 'Tôi không tìm thấy thông tin này trong các tài liệu được cung cấp. Các tài liệu chỉ đề cập đến tổ chức quân đội nhà Trần, quan hệ đối ngoại với Chiêm Thành, một số sự kiện thời Anh Tông – Thái Tông, và không có ghi chép nào về tác giả của bản "Hịch t'
- Q12 en: rank 3, answer ok | Who founded the Truc Lam Zen school?
- Q13 vi: rank None, answer WRONG | Ai chiếm ngôi nhà Trần?
  - got: 'Theo các tài liệu, người chiếm (đoạt) ngôi của nhà Trần là **Dương Nhật Lễ** (còn gọi là Trần Nhật Kiên) — người không có miếu hiệu, được gọi theo thụy hiệu là "Hôn Đức công", trị vì 18 tháng 7 năm 1369 đến tháng 12 năm 1370 với niên hiệu Đại Định, L'
- Q13 en: rank None, answer ok | Who usurped the throne from the Tran dynasty?
- Q15 en: rank 3, answer ok | Who arranged the transfer of the throne from the Ly to the Tran?
