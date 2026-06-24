import pandas as pd
import os

def grade_answer_sheet(correct_answer_path, student_answer_path):
    """
    批改答题卡，对比正确答案和学生答案，统计答对数量
    
    参数:
    correct_answer_path: 正确答案表格文件路径（支持.xlsx/.csv）
    student_answer_path: 学生答案表格文件路径（支持.xlsx/.csv）
    
    返回:
    dict: 包含答对题数、总题数、正确率的结果字典
    """
    # ====================== 关键配置（请根据你的表格修改这两行！）======================
    QUESTION_COL_NAME = "题号"    # 替换成你表格里的“题号”列名（比如“题目编号”“序号”）
    ANSWER_COL_NAME = "答案"      # 替换成你表格里的“答案”列名（比如“正确答案”“选项”）
    # ================================================================================

    # 读取表格文件（自动识别Excel/CSV格式）
    def read_table(file_path):
        try:
            if file_path.endswith('.xlsx'):
                return pd.read_excel(file_path)
            elif file_path.endswith('.csv'):
                return pd.read_csv(file_path, encoding='utf-8')
            else:
                raise ValueError("仅支持.xlsx和.csv格式的表格文件")
        except FileNotFoundError:
            raise FileNotFoundError(f"文件 {file_path} 不存在，请检查路径是否正确")
        except Exception as e:
            raise Exception(f"读取文件失败: {str(e)}")

    # 读取正确答案和学生答案
    try:
        correct_df = read_table(correct_answer_path)
        student_df = read_table(student_answer_path)
    except Exception as e:
        print(f"文件读取错误: {e}")
        return None

    # 数据校验：确保指定列名存在
    if QUESTION_COL_NAME not in correct_df.columns or ANSWER_COL_NAME not in correct_df.columns:
        print(f"正确答案表格格式错误！请确保包含'{QUESTION_COL_NAME}'和'{ANSWER_COL_NAME}'两列")
        print(f"你的表格当前列名：{list(correct_df.columns)}")
        return None
    if QUESTION_COL_NAME not in student_df.columns or ANSWER_COL_NAME not in student_df.columns:
        print(f"学生答案表格格式错误！请确保包含'{QUESTION_COL_NAME}'和'{ANSWER_COL_NAME}'两列")
        print(f"你的表格当前列名：{list(student_df.columns)}")
        return None

    # 按题号排序，确保对比顺序一致
    correct_df = correct_df.sort_values(QUESTION_COL_NAME).reset_index(drop=True)
    student_df = student_df.sort_values(QUESTION_COL_NAME).reset_index(drop=True)

    # 校验题号是否完全匹配
    if not correct_df[QUESTION_COL_NAME].equals(student_df[QUESTION_COL_NAME]):
        print("警告：正确答案和学生答案的题号不匹配！")
        print(f"正确答案题号：{list(correct_df[QUESTION_COL_NAME])}")
        print(f"学生答案题号：{list(student_df[QUESTION_COL_NAME])}")
        return None

    # 逐题对比答案（忽略大小写，如A和a视为相同）
    total_questions = len(correct_df)
    correct_count = 0
    wrong_questions = []

    for idx in range(total_questions):
        question_num = correct_df.loc[idx, QUESTION_COL_NAME]
        correct_ans = str(correct_df.loc[idx, ANSWER_COL_NAME]).strip().upper()
        student_ans = str(student_df.loc[idx, ANSWER_COL_NAME]).strip().upper()

        if correct_ans == student_ans:
            correct_count += 1
        else:
            wrong_questions.append({
                '题号': question_num,
                '正确答案': correct_ans,
                '学生答案': student_ans
            })

    # 计算正确率
    accuracy = (correct_count / total_questions) * 100 if total_questions > 0 else 0

    # 输出批改结果
    print("=" * 50)
    print("                答题卡批改结果")
    print("=" * 50)
    print(f"总题数：{total_questions}")
    print(f"答对题数：{correct_count}")
    print(f"正确率：{accuracy:.2f}%")
    print("=" * 50)

    if wrong_questions:
        print("\n答错的题目详情：")
        for q in wrong_questions:
            print(f"题号{q['题号']}：正确答案={q['正确答案']}，学生答案={q['学生答案']}")

    # 返回结果字典
    return {
        '总题数': total_questions,
        '答对题数': correct_count,
        '正确率': accuracy,
        '答错题目': wrong_questions
    }

# 主程序入口
if __name__ == "__main__":
    # ====================== 文件路径配置（请根据你的实际路径修改！）======================
    # 方法1：绝对路径（推荐，复制文件属性里的路径，把\改成/）
    CORRECT_ANSWER_FILE = "D:/gongzijiesuan/考试/correct_answers.xlsx"
    STUDENT_ANSWER_FILE = "D:/gongzijiesuan/考试/student_answers.xlsx"

    # 方法2：如果文件和程序在同一文件夹，也可以用相对路径（二选一即可）
    # CORRECT_ANSWER_FILE = "correct_answers.xlsx"
    # STUDENT_ANSWER_FILE = "student_answers.xlsx"
    # ================================================================================

    # 检查文件是否存在
    if not os.path.exists(CORRECT_ANSWER_FILE):
        print(f"错误：正确答案文件 {CORRECT_ANSWER_FILE} 不存在！")
    elif not os.path.exists(STUDENT_ANSWER_FILE):
        print(f"错误：学生答案文件 {STUDENT_ANSWER_FILE} 不存在！")
    else:
        # 执行批改
        result = grade_answer_sheet(CORRECT_ANSWER_FILE, STUDENT_ANSWER_FILE)