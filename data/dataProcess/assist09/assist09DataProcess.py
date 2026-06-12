import json

# all_data_path = './student_log_kt_None'
# with open(all_data_path, 'r') as f:
#     all_data = f.readlines()
#
# kc_set = set()
# for line in all_data:
#     line = json.loads(line)
#     for item in line:
#         kc_set.add(item[0])
#
# kc_num = len(kc_set)
# print(kc_num)

import ast

# assist09 数据稀疏度：91.14%
def calculate_sparsity(file_path, num_concepts):
    num_students = 0
    unique_interactions = 0

    # 逐行读取解析文件
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            try:
                # 解析每一行的字符串列表
                records = ast.literal_eval(line.strip())
                if len(records) > 0:
                    num_students += 1

                    # 提取该学生作答过的所有知识点编号，并使用 set 进行去重
                    concepts_attempted = [item[0] for item in records]

                    # 累加实际的交互对数量
                    unique_interactions += len(concepts_attempted)
            except Exception as e:
                continue

    # 计算稀疏性
    total_possible_interactions = num_students * num_concepts
    sparsity = 1 - (unique_interactions / total_possible_interactions)

    # 打印结果
    print(f"学生总人数 (|U|): {num_students}")
    print(f"知识概念总数 (|K|): {num_concepts}")
    print(f"理论最大交互空间 (|U| x |K|): {total_possible_interactions}")
    print(f"实际发生的唯一交互对 (|R|): {unique_interactions}")
    print(f"交互数据稀疏性 (S_inter): {sparsity:.4f} ({sparsity * 100:.2f}%)")


# 执行计算
calculate_sparsity("student_log_kt_None", 123)

