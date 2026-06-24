# GPA計算器（京都情報大学院大学 基準）
# 评价表示对应 GPA
gpa_table = {
    "A+": 4.00,
    "A": 4.00,
    "A-": 3.66,
    "B+": 3.33,
    "B": 3.00,
    "B-": 2.66,
    "C+": 2.33,
    "C": 2.00,
    "C-": 1.66,
    "F": 0.00
}

def calculate_gpa():
    print("京都情報大学院大学 GPA 計算器")
    print("科目の評価を入力してください（例：A+, A, B+, C- ...）")
    print("入力完毕後，输入 'end' 结束。")

    gpa_list = []
    while True:
        grade = input("評価表示を入力: ").strip()
        if grade.lower() == "end":
            break
        if grade in gpa_table:
            gpa_list.append(gpa_table[grade])
        else:
            print("無効な評価です。再入力してください。")

    if gpa_list:
        total_courses = len(gpa_list)
        average_gpa = sum(gpa_list) / total_courses
        print(f"\n科目数: {total_courses}")
        print(f"GPAリスト: {gpa_list}")
        print(f"平均GPA: {average_gpa:.2f}")
    else:
        print("入力された科目がありません。")

# 実行
calculate_gpa()