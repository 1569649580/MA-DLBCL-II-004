import json
import re

# 读取文件
with open('excel_data_infos.json', 'r', encoding='utf-8') as f:
    excel_data = json.load(f)

with open('spec_content_generator.json', 'r', encoding='utf-8') as f:
    spec_data = json.load(f)

# 构建表单到字段的映射
form_fields_map = {}
for form_name, fields in excel_data.items():
    form_fields_map[form_name] = set(fields)

# 表单别名映射（spec中出现的简写/别名 → excel_data_infos中的标准表单名）
form_aliases = {
    '不良事件': '不良事件_AE',
    '合并用药': '合并用药_CM',
    '既往/现病史': '既往_现病史_MH',
    '既往病史': '既往_现病史_MH',
    '12导联心电图': '12导联心电图_EG',
    '超声心动图': '超声心动图_UCG',
    'ECOG评分': 'ECOG评分_ECOG',
    '生存随访': '生存随访_FU',
    '妊娠试验': '妊娠试验_HCG',
    '生命体征': '生命体征_VS',
    '体格检查': '体格检查_全面_PE',
    '体重': '生命体征_VS',  # 体重在生命体征表中
    '病毒学定性检查': '病毒学定性检查_XH',
    '血常规': '实验室检查_LB',
    '血生化': '实验室检查_LB',
    '尿常规': '实验室检查_LB',
    '24h尿蛋白定量': '实验室检查_LB',
    '大便常规': '实验室检查_LB',
    '血脂肪酶': '实验室检查_LB',
    '凝血功能': '实验室检查_LB',
    '甲状腺功能': '实验室检查_LB',
    '心肌酶谱': '实验室检查_LB',
    '血淀粉酶': '实验室检查_LB',
    '血沉': '实验室检查_LB',
    'β2微球蛋白': '实验室检查_LB',
    'HBV-DNA定量': '病毒学定量检查_XHO',
    'HCV-RNA定量': '病毒学定量检查_XHO',
    '研究总结页': '研究总结页_DS',
    '卡瑞利珠单抗治疗结束页': '卡瑞利珠单抗治疗结束页_EOTEX1',
    '利妥昔单抗治疗结束页': '利妥昔单抗治疗结束页_EOTEX2',
}

# 从数据点中解析涉及的表单和字段
def parse_data_points(data_point_str):
    # 分割多个数据点
    data_points = data_point_str.strip().split('\n')
    results = []
    for dp in data_points:
        # 匹配格式: [访视期]-[表单名]-[字段名]
        match = re.match(r'\[([^\]]*)\]-\[([^\]]*)\]-\[([^\]]*)\]', dp.strip())
        if match:
            visit = match.group(1)
            form_name = match.group(2)
            fields = match.group(3)
            results.append({
                'visit': visit,
                'form_name': form_name,
                'fields': fields,
                'raw': dp.strip()
            })
    return results

# 验证函数
def validate_check_item(item, idx):
    check_id = item.get('核查编号', '')
    data_point_str = item.get('数据点', '')
    
    # 解析数据点
    parsed_points = parse_data_points(data_point_str)
    if not parsed_points:
        return {
            'index': idx,
            'check_id': check_id,
            'category': '未知',
            'forms': 'N/A',
            'fields': 'N/A',
            'status': '无效',
            'issue': '无法解析数据点格式'
        }
    
    # 收集涉及的表单和字段
    forms_involved = set()
    fields_involved = set()
    issues = []
    
    for point in parsed_points:
        form_name = point['form_name']
        fields_str = point['fields']
        
        # 获取标准表单名
        if form_name in form_aliases:
            standard_form = form_aliases[form_name]
        elif form_name in form_fields_map:
            standard_form = form_name
        else:
            issues.append(f'表单"{form_name}"不存在')
            continue
        
        forms_involved.add(standard_form)
        
        # 检查字段
        if fields_str == 'ALL':
            continue
        
        # 分割多个字段
        field_list = [f.strip() for f in fields_str.split('/')]
        for field in field_list:
            fields_involved.add(field)
            
            # 特殊处理：实验室检查模块
            if standard_form == '实验室检查_LB':
                # 对于实验室检查，检查"模块名称"或"检查项目"字段
                module_names = ['血常规', '血生化', '尿常规', '24h尿蛋白定量', 
                               '大便常规', '血脂肪酶', '凝血功能', '甲状腺功能',
                               '心肌酶谱', '血淀粉酶', '血沉', 'β2微球蛋白']
                if form_name in module_names:
                    continue  # 模块名称本身不是字段
            
            # 检查字段是否存在
            if standard_form in form_fields_map:
                if field not in form_fields_map[standard_form]:
                    # 尝试模糊匹配
                    found = False
                    for existing_field in form_fields_map[standard_form]:
                        if field in existing_field or existing_field in field:
                            found = True
                            break
                    if not found:
                        issues.append(f'表单"{standard_form}"中不存在字段"{field}"')
    
    # 确定类别（根据核查ID前缀推断，不依赖"类别"字段）
    if check_id.startswith('AE_'):
        category = 'AE'
    elif check_id.startswith('CM_'):
        category = 'CM'
    elif check_id.startswith('DM_'):
        category = 'DM'
    elif check_id.startswith('DS_'):
        category = 'DS'
    elif check_id.startswith('ECG_'):
        category = 'ECG'
    elif check_id.startswith('ECHO_'):
        category = 'ECHO'
    elif check_id.startswith('ECOG_'):
        category = 'ECOG'
    elif check_id.startswith('EOTA_'):
        category = 'EOTA'
    elif check_id.startswith('EOTB_'):
        category = 'EOTB'
    elif check_id.startswith('FU_'):
        category = 'FU'
    elif check_id.startswith('HBV_'):
        category = 'HBV'
    elif check_id.startswith('HCG_'):
        category = 'HCG'
    elif check_id.startswith('HCV_'):
        category = 'HCV'
    elif check_id.startswith('LB'):
        category = 'LB'
    elif check_id.startswith('MH_'):
        category = 'MH'
    elif check_id.startswith('PE_'):
        category = 'PE'
    elif check_id.startswith('VS_'):
        category = 'VS'
    elif check_id.startswith('WT_'):
        category = 'WT'
    elif check_id.startswith('XH_'):
        category = 'XH'
    else:
        category = '其他'
    
    # 确定状态
    if not issues:
        status = '有效'
    elif len(issues) == len(parsed_points):
        status = '无效'
    else:
        status = '部分有效'
    
    return {
        'index': idx,
        'check_id': check_id,
        'category': category,
        'forms': ', '.join(sorted(forms_involved)) if forms_involved else 'N/A',
        'fields': ', '.join(sorted(fields_involved)) if fields_involved else 'N/A',
        'status': status,
        'issue': '; '.join(issues) if issues else ''
    }

# 执行验证
valid_count = 0
partial_valid_count = 0
invalid_count = 0
validation_results = []

for idx, item in enumerate(spec_data, 1):
    result = validate_check_item(item, idx)
    validation_results.append(result)
    
    if result['status'] == '有效':
        valid_count += 1
    elif result['status'] == '部分有效':
        partial_valid_count += 1
    else:
        invalid_count += 1

# 输出验证报告
print('## 核查条目验证报告')
print()
print('### 验证统计')
print(f'- 总核查条目数: {len(spec_data)}')
print(f'- 有效条目数: {valid_count}')
print(f'- 部分有效条目数: {partial_valid_count}')
print(f'- 无效条目数: {invalid_count}')
print()
print('### 详细验证结果')
print()
print('| 序号 | 核查ID | 类别 | 涉及表单 | 涉及字段 | 状态 | 问题描述 |')
print('| ---- | ------ | ---- | -------- | -------- | ---- | -------- |')

for result in validation_results:
    # 截断过长的字段和问题描述以适应表格
    fields = result['fields'][:50] + '...' if len(result['fields']) > 50 else result['fields']
    issue = result['issue'][:50] + '...' if len(result['issue']) > 50 else result['issue']
    
    print(f"| {result['index']} | {result['check_id']} | {result['category']} | {result['forms'][:30]} | {fields} | {result['status']} | {issue} |")
