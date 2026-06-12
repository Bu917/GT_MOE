import pandas as pd
import os
import json
from longling import wf_open
from tqdm import tqdm
import random

dataset = 'assist15'

read_path = f'data/dataProcess/{dataset}/train_valid.csv'
save_dir = f'data/dataProcess/{dataset}' 

# 1. 读取数据
df = pd.read_csv(read_path)

# 2. 提取所有 unique concepts
skills = set()
for s in df['concepts'].dropna():
    skills.update([x.strip() for x in s.split(',') if x.strip()!=''])

# 尝试按数字排序，如果失败则按字符串排序
try:
    skills = sorted(list(skills), key=lambda x: int(x))
except ValueError:
    skills = sorted(list(skills))

# 3. 生成映射表 DataFrame
out_df = pd.DataFrame({
    'skill_id': skills,                          # 原 skill_name 的值
    'skill_id_c': range(1, len(skills)+1)        # 连续的 canonical id
})

# 4. 保存 skill_map.csv
# 确保输出目录存在
os.makedirs(save_dir, exist_ok=True)
out_df.to_csv(f'{save_dir}/skill_map.csv', index=False, encoding='utf-8')

# ---------------------------------------------------------
# 以下是新增部分：将 concepts 映射为 skill_id_c 并保存
# ---------------------------------------------------------

# A. 构建映射字典: skill_id (原skill_name) -> skill_id_c
name_to_idc = dict(zip(out_df['skill_id'], out_df['skill_id_c']))

# B. 定义转换函数
def map_concepts_to_ids(concepts_str):
    if pd.isna(concepts_str) or str(concepts_str).strip() == '':
        return concepts_str
    
    # 拆分 -> 映射 -> 合并
    # 注意：这里假设 concepts_str 里的项都能在 name_to_idc 找到（因为 skills 就是从这里提取的）
    mapped_ids = [str(name_to_idc[x.strip()]) for x in str(concepts_str).split(',') if x.strip() != '']
    
    return ','.join(mapped_ids)

# C. 应用转换
df['concepts'] = df['concepts'].apply(map_concepts_to_ids)

# D. 保存 train_valid_update.csv
df.to_csv(f'{save_dir}/train_valid_update.csv', index=False, encoding='utf-8')

print(f"处理完成！\n映射表已保存至: {save_dir}/skill_map.csv\n转换后数据已保存至: {save_dir}/train_valid_update.csv")


#2 graph_vertex.json 和 student_log_kt_None

# 读取 skill_map.csv 文件
# 相对路径：直接从当前 notebook 所在目录开始
input_file = f'{save_dir}/skill_map.csv'
data = pd.read_csv(input_file)

# 合并 skill_name 和 skill_id 为字典
#skill_map = dict(zip(data['skill_name'], data['skill_id_c']))
skill_map = dict(zip(data['skill_id'], data['skill_id_c']))#因为很多数据集没有skill_name，且skill_name没什么用，直接换成原id吧

# 保存为 graph_vertex.json 文件
output_file = f'{save_dir}/graph_vertex.json'
with open(output_file, 'w') as f:
    json.dump(skill_map, f, indent=4)

print(f"文件已成功保存到 {output_file}")

# 读取 test.csv 文件
# 注意：之前生成的文件名是 train_valid_update.csv
input_file = f'{save_dir}/train_valid_update.csv'
data = pd.read_csv(input_file)
# 获取 concepts 和 responses 字段
concepts_list = data['concepts'].apply(lambda x: x.split(","))
responses_list = data['responses'].apply(lambda x: x.split(","))
# 拼接两个字段
output_data = []
for concepts, responses in zip(concepts_list, responses_list):
    combined = [[int(concept), int(response)] for concept, response in zip(concepts, responses)]
    output_data.append(combined)
    # 保存到 assist15.txt 文件
output_file = f'{save_dir}/student_log_kt_None'
with open(output_file, 'w') as f:
    for line in output_data:
        f.write(json.dumps(line) + "\n")

print(f"文件已成功保存到 {output_file}")



# 3 split


data_path = f'{save_dir}/student_log_kt_None'
with open(data_path, 'r', encoding="utf-8") as f:
    datatxt = f.readlines()

dataOff_path = f'{save_dir}/dataOff'
dataRec_path = f'{save_dir}/dataRec'

random.shuffle(datatxt)
with wf_open(dataOff_path) as wf1, wf_open(dataRec_path) as wf2:
    for i, line in tqdm(enumerate(datatxt), 'splitting...', total=len(datatxt)):
        session = json.loads(line)
        if i <= int(len(datatxt)/2):
            print(json.dumps(session), file=wf1)
        else:
            print(json.dumps(session), file=wf2)
