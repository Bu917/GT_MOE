import json
import numpy as np

# 根据之前的代码保留全局变量设置
# 请根据实际情况确认 knowledge_n (知识点总数) 是否需要调整
# 这里的 123 是基于原文件的设定
# exer_n = 17746
knowledge_n = 100
# student_n = 4163
edge_dic_deno = {}


def constructDependencyMatrix():
    # 修改文件名以匹配新格式文件
    data_file = 'student_log_kt_None'

    # 初始化计数矩阵
    knowledgeCorrect = np.zeros([knowledge_n, knowledge_n])

    print(f"开始读取文件: {data_file} ...")

    with open(data_file, 'r', encoding='utf8') as i_f:
        for line in i_f:
            line = line.strip()
            if not line:
                continue

            try:
                # 解析每一行的学生日志数据
                # 格式: [[kc, score], [kc, score], ...]
                logs = json.loads(line)
            except json.JSONDecodeError:
                print(f"跳过无法解析的行: {line[:50]}...")
                continue

            # 如果日志数量少于2，无法计算转换关系，跳过
            if len(logs) < 2:
                continue

            # 遍历学生的每条日志记录（除了最后一条）
            for i in range(len(logs) - 1):
                # 获取当前时刻 t 和下一时刻 t+1 的记录
                prev_log = logs[i]
                next_log = logs[i + 1]

                # 新格式：[knowledge_code, score]
                prev_kc = prev_log[0]
                prev_score = prev_log[1]

                next_kc = next_log[0]
                next_score = next_log[1]

                # 核心逻辑：如果连续两次回答正确 (score == 1)
                if prev_score == 1 and next_score == 1:
                    # 获取知识点ID
                    ki = prev_kc - 1
                    kj = next_kc - 1

                    # 避免自循环，并确保ID在范围内
                    if ki != kj:
                        if 0 <= ki < knowledge_n and 0 <= kj < knowledge_n:
                            # 更新 n_{ij} (同时答对 ki 和 kj 的计数)
                            knowledgeCorrect[ki][kj] += 1.0

                            # 更新 n_{i*} (答对 ki 的总次数，作为分母)
                            if ki in edge_dic_deno.keys():
                                edge_dic_deno[ki] += 1
                            else:
                                edge_dic_deno[ki] = 1

    print("矩阵构建完成，开始计算转移概率...")

    # 计算转移矩阵 (Transition Matrix)
    knowledgeDirected = np.zeros([knowledge_n, knowledge_n])
    for i in range(knowledge_n):
        for j in range(knowledge_n):
            if i != j:
                if i in edge_dic_deno.keys() and edge_dic_deno[i] > 0:
                    knowledgeDirected[i][j] = knowledgeCorrect[i][j] / edge_dic_deno[i]

    # 归一化处理 (Min-Max Scaling)
    o = np.zeros([knowledge_n, knowledge_n])
    min_c = 100000.0  # 初始化一个较大值
    max_c = 0.0

    # 第一次遍历寻找最大最小值
    for i in range(knowledge_n):
        for j in range(knowledge_n):
            if knowledgeCorrect[i][j] > 0 and i != j:
                min_c = min(min_c, knowledgeDirected[i][j])
                max_c = max(max_c, knowledgeDirected[i][j])

    # 第二次遍历进行归一化并计算均值
    s_o = 0
    l_o = 0
    for i in range(knowledge_n):
        for j in range(knowledge_n):
            if knowledgeCorrect[i][j] > 0 and i != j:
                if max_c - min_c != 0:
                    o[i][j] = (knowledgeDirected[i][j] - min_c) / (max_c - min_c)
                else:
                    o[i][j] = 0
                l_o += 1
                s_o += o[i][j]

    # 计算阈值
    avg = 0
    if l_o > 0:
        avg = s_o / l_o  # 平均值

    # 原代码中的阈值处理逻辑
    avg = avg * avg
    avg = avg * avg  # 相当于 avg 的 4 次方

    print(f"计算阈值 avg: {avg}")

    # 生成图结构字符串和边矩阵
    graph = ''
    edge = np.zeros([knowledge_n, knowledge_n])
    edge_count = 0

    for i in range(knowledge_n):
        for j in range(knowledge_n):
            if i != j and o[i][j] >= avg:
                graph += str(i) + '\t' + str(j) + '\n'
                edge[i][j] = 1
                edge_count += 1

    print(f"概念图构建完成，共生成 {edge_count} 条边。")
    return graph


if __name__ == '__main__':
    # 执行主函数
    result_graph = constructDependencyMatrix()

    # 将结果写入文件（可选）
    output_file = 'knowledgeGraph.txt'
    with open(output_file, 'w', encoding='utf8') as f:
        f.write(result_graph)

    print(f"结果已保存至 {output_file}")
    # print(result_graph) # 如果需要直接打印，取消注释