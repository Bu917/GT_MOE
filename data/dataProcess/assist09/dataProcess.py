import json

all_data_path = './student_log_kt_None'
with open(all_data_path, 'r') as f:
    all_data = f.readlines()

kc_set = set()
for line in all_data:
    line = json.loads(line)
    for item in line:
        kc_set.add(item[0])

kc_num = len(kc_set)
print(kc_num)