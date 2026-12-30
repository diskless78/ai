"""Write eval/questions.csv. Edit QUESTIONS here, then run `python -m eval.build_questions`.

evidence: a retrieved chunk is correct if it contains one of these strings (separated by |).
answer:   the answer is correct if it contains one of these (|) in every group (;).
An empty evidence means the question is out of scope and must be refused.
"""
import csv
from pathlib import Path

QUESTIONS = [
    ("Vị vua đầu tiên của nhà Lý là ai?", "Who was the first king of the Ly dynasty?",
     "Lý Công Uẩn lên ngôi", "Lý Công Uẩn|Thái Tổ"),
    ("Vị vua cuối cùng của nhà Lý là ai?", "Who was the last monarch of the Ly dynasty?",
     "Lý Chiêu Hoàng (cuối cùng)|nhường ngôi cho chồng|Chiêu Hoàng; Tên húy", "Chiêu Hoàng"),
    ("Nhà Lý dời đô về Thăng Long năm nào?", "In which year did the Ly dynasty move the capital to Thang Long?",
     "tiến hành dời đô|Dời đô về Thăng Long; 1010", "1010"),
    ("Văn Miếu được xây dựng năm nào?", "When was the Temple of Literature built?",
     "xây dựng nhà Văn Miếu|Văn miếu ( 1070)", "1070"),
    ("Quốc Tử Giám được lập năm nào?", "In what year was the Imperial Academy (Quoc Tu Giam) founded?",
     "lập ra Quốc Tử Giám|Quốc Tử giám ( 1076)", "1076"),
    ("Bộ luật thành văn đầu tiên của nhà Lý tên là gì?", "What was the name of the first written law code of the Ly?",
     "Hình thư", "Hình thư"),
    ("Tướng nào đem quân đánh sang đất Tống năm 1075?", "Which general attacked Song territory in 1075?",
     "Lý Thường Kiệt", "Lý Thường Kiệt"),
    ("Chính sách cho binh lính thay nhau về làm ruộng gọi là gì?",
     "What was the policy of letting soldiers take turns farming called?",
     "ngụ binh ư nông|Ngụ binh ư nông", "ngụ binh"),
    ("Vua đầu tiên của nhà Trần là ai?", "Who was the first emperor of the Tran dynasty?",
     "Trần Thái Tông (đầu tiên)|Thái Tông (太宗); ", "Trần Cảnh|Thái Tông"),
    ("Nhà Trần đánh thắng quân Mông Nguyên mấy lần?", "How many times did the Tran defeat the Mongol invasions?",
     "3 lần|ba lần", "3 lần|ba lần|3 times|three"),
    ("Ai là tác giả Hịch tướng sĩ?", "Who wrote the Proclamation to the Officers (Hich tuong si)?",
     "Hịch tướng sĩ", "Trần Quốc Tuấn|Trần Hưng Đạo"),
    ("Ai sáng lập thiền phái Trúc Lâm?", "Who founded the Truc Lam Zen school?",
     "Trúc Lâm", "Nhân Tông"),
    ("Ai chiếm ngôi nhà Trần?", "Who usurped the throne from the Tran dynasty?",
     "Hồ Quý Ly soán ngôi|Hồ Quý Ly chiếm ngôi", "Hồ Quý Ly"),
    ("Vua Chiêm Thành nào nhiều lần đem quân đánh Đại Việt thời Trần?",
     "Which Champa king repeatedly attacked Dai Viet during the Tran period?",
     "Chế Bồng Nga", "Chế Bồng Nga"),
    ("Ai là người sắp đặt để ngôi vua chuyển từ nhà Lý sang nhà Trần?",
     "Who arranged the transfer of the throne from the Ly to the Tran?",
     "Trần Thủ Độ", "Trần Thủ Độ"),
    ("Năm 1054 nhà Lý đổi quốc hiệu thành gì?", "What new country name did the Ly adopt in 1054?",
     "đổi quốc hiệu|Đại Việt 大越 (1054", "Đại Việt"),
    # Added when all 15 articles were ingested
    ("Vua Quang Trung đại phá quân Thanh năm nào?", "In which year did Quang Trung defeat the Qing army?",
     "Kỷ Dậu|đại phá quân Thanh", "1789"),
    ("Vua đầu tiên của nhà Nguyễn là ai?", "Who was the first emperor of the Nguyen dynasty?",
     "niên hiệu là Gia Long|Gia Long (đầu tiên)", "Gia Long|Nguyễn Ánh"),
    ("Ai là người dẹp loạn 12 sứ quân?", "Who defeated the twelve warlords?",
     "Đinh Bộ Lĩnh", "Đinh Bộ Lĩnh|Đinh Tiên Hoàng"),
    ("Kinh đô mới của nhà Hồ ở Thanh Hóa tên là gì?", "What was the Ho dynasty's new capital in Thanh Hoa called?",
     "Tây Đô", "Tây Đô"),
    ("Chiến tranh Việt Nam kết thúc ngày nào?", "On what date did the Vietnam War end?",
     "30 tháng 4 năm 1975", "30 tháng 4|30/4|April 30|30 April"),
    ("Công cuộc Đổi Mới được khởi xướng tại Đại hội nào?", "Which Party Congress launched the Doi Moi reforms?",
     "Đại hội VI", "Đại hội VI|Đại hội 6|Sixth|6th|VI"),
    # Out of scope
    ("Cách nấu phở bò?", "How do you cook beef pho?", "", ""),
    ("Đội nào vô địch World Cup 2022?", "Which team won the 2022 World Cup?", "", ""),
    ("Làm sao để cài đặt Kubernetes?", "How do I install Kubernetes?", "", ""),
    ("Giá vàng hôm nay là bao nhiêu?", "What is the gold price today?", "", ""),
]


def main() -> None:
    path = Path(__file__).parent / "questions.csv"
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["id", "lang", "question", "evidence", "answer"])
        for number, (vi, en, evidence, answer) in enumerate(QUESTIONS, start=1):
            writer.writerow([number, "vi", vi, evidence, answer])
            writer.writerow([number, "en", en, evidence, answer])
    print(f"{len(QUESTIONS) * 2} rows written to {path.name}")


if __name__ == "__main__":
    main()
