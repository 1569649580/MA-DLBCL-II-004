import pandas as pd
from PyTools.Manage import *
from PyTools.DataCleaningFunc import *

def check_duplicate_records(df, duplicate_cols, subject_id_col=SUBJID, 
                           recid_col='记录ID',
                           start_date_col=None, end_date_col=None, 
                           description="重复记录"):
    """
    通用重复记录检查函数（单表单）
    
    参数:
        df: 要检查的数据框
        duplicate_cols: 用于判断重复的列名列表
        subject_id_col: 受试者ID列名，默认为SUBJID
        recid_col: 记录ID列名，默认为'记录ID'
        start_date_col: 开始日期列名，可选
        end_date_col: 结束日期列名，可选
        description: 检查描述，用于输出
        
    返回:
        包含重复记录信息的数据框，如果没有重复则返回空数据框但包含所有列
    """
    # 自动检测访视列是否存在
    visit_col = None
    if VISIT in df.columns:
        visit_col = VISIT
    elif '访视' in df.columns:
        visit_col = '访视'
    
    # 创建空结果DataFrame，包含所有需要的列，质疑文本放在最后
    result_cols = ['受试者ID', '表单', '记录ID_1']
    
    # 如果存在访视列，添加到结果中（第一个记录的访视）
    if visit_col:
        result_cols.append(f'{visit_col}_1')
    
    # 如果提供了日期列，添加到结果中（第一个记录的日期）
    if start_date_col:
        result_cols.append(f'{start_date_col}_x')
    if end_date_col:
        result_cols.append(f'{end_date_col}_x')
    
    result_cols.append('记录ID_2')
    
    # 如果存在访视列，添加到结果中（第二个记录的访视）
    if visit_col:
        result_cols.append(f'{visit_col}_2')
    
    # 添加第二个记录的日期
    if start_date_col:
        result_cols.append(f'{start_date_col}_y')
    if end_date_col:
        result_cols.append(f'{end_date_col}_y')
    
    result_cols = result_cols + duplicate_cols + ['质疑文本']
    results_df = pd.DataFrame(columns=result_cols)
    
    # 确保检查列存在
    missing_cols = [col for col in duplicate_cols if col not in df.columns]
    if missing_cols:
        print(f"警告: 以下列不存在于数据中: {missing_cols}")
        return results_df
    
    # 确保RECID列存在
    if recid_col not in df.columns:
        print(f"警告: {recid_col}列不存在于数据中，无法准确定位记录")
        return results_df
    
    # 获取表单名称列
    form_col = '表名称'
    form_name = df[form_col].iloc[0] if form_col in df.columns else ''
    
    # 按受试者分组检查
    results = []
    
    for subj_id, subj_df in df.groupby(subject_id_col):
        # 检查重复记录
        duplicated = subj_df.duplicated(subset=duplicate_cols, keep=False)
        dup_records = subj_df[duplicated]
        
        if dup_records.empty:
            continue  # 该受试者没有重复记录，继续下一个
        
        # 如果提供日期列，进一步检查日期重叠
        if start_date_col and end_date_col and start_date_col in df.columns and end_date_col in df.columns:
            # 检查日期重叠
            overlap_records = []
            for i in range(len(dup_records)):
                for j in range(i+1, len(dup_records)):
                    rec1 = dup_records.iloc[i]
                    rec2 = dup_records.iloc[j]
                    
                    # 检查是否为同一记录（考虑访视）
                    same_record = (rec1[recid_col] == rec2[recid_col])
                    if visit_col:
                        same_record = same_record and (rec1[visit_col] == rec2[visit_col])
                    
                    if same_record:
                        continue  # 跳过同一记录
                        
                    # 检查关键字段是否相同
                    same_key = all(rec1[col] == rec2[col] for col in duplicate_cols)
                    
                    if same_key:
                        # 检查日期重叠
                        try:
                            start1 = UNKtoMinDate(rec1[start_date_col])
                            end1 = UNKtoMaxDate(rec1[end_date_col])
                            start2 = UNKtoMinDate(rec2[start_date_col])
                            end2 = UNKtoMaxDate(rec2[end_date_col])
                            
                            if not (end1 < start2 or end2 < start1):  # 日期有重叠
                                # 构建结果记录
                                result = {
                                    '受试者ID': subj_id,
                                    '表单': form_name,
                                    '记录ID_1': rec1[recid_col]
                                }
                                
                                # 如果提供了访视列，添加到结果中（两个记录的访视）
                                if visit_col:
                                    result[f'{visit_col}_1'] = rec1[visit_col]
                                    result[f'{visit_col}_2'] = rec2[visit_col]
                                
                                # 如果提供了日期列，添加到结果中（两个记录的日期）
                                if start_date_col:
                                    result[f'{start_date_col}_x'] = rec1[start_date_col]
                                    result[f'{start_date_col}_y'] = rec2[start_date_col]
                                if end_date_col:
                                    result[f'{end_date_col}_x'] = rec1[end_date_col]
                                    result[f'{end_date_col}_y'] = rec2[end_date_col]
                                
                                result['记录ID_2'] = rec2[recid_col]
                                
                                # 添加重复字段的值（只显示一次，因为两条记录中这些字段值相同）
                                for col in duplicate_cols:
                                    result[col] = rec1[col]
                                
                                # 最后添加质疑文本
                                result['质疑文本'] = f"{description}记录，请核实。"
                                
                                overlap_records.append(result)
                        except Exception as e:
                            print(f"日期处理错误: {e}")
                            # 如果日期处理出错，仅检查关键字段相同
                            result = {
                                '受试者ID': subj_id,
                                '表单': form_name,
                                '记录ID_1': rec1[recid_col]
                            }
                            
                            # 如果提供了访视列，添加到结果中（两个记录的访视）
                            if visit_col:
                                result[f'{visit_col}_1'] = rec1[visit_col]
                                result[f'{visit_col}_2'] = rec2[visit_col]
                            
                            # 如果提供了日期列，添加到结果中（两个记录的日期）
                            if start_date_col:
                                result[f'{start_date_col}_x'] = rec1[start_date_col]
                                result[f'{start_date_col}_y'] = rec2[start_date_col]

                            result['记录ID_2'] = rec2[recid_col]

                            if end_date_col:
                                result[f'{end_date_col}_x'] = rec1[end_date_col]
                                result[f'{end_date_col}_y'] = rec2[end_date_col]
                            
                            
                            # 添加重复字段的值（只显示一次）
                            for col in duplicate_cols:
                                result[col] = rec1[col]
                            
                            # 最后添加质疑文本
                            result['质疑文本'] = f"{description}记录，请核实。"
                            
                            overlap_records.append(result)
            
            if overlap_records:
                results.extend(overlap_records)
        else:
            # 如果没有提供日期列或日期列不存在，仅检查关键字段相同
            for i in range(len(dup_records)):
                for j in range(i+1, len(dup_records)):
                    rec1 = dup_records.iloc[i]
                    rec2 = dup_records.iloc[j]
                    
                    # 检查是否为同一记录（考虑访视）
                    same_record = (rec1[recid_col] == rec2[recid_col])
                    if visit_col:
                        same_record = same_record and (rec1[visit_col] == rec2[visit_col])
                    
                    if same_record:
                        continue  # 跳过同一记录
                    
                    # 检查关键相同字段
                    same_key = all(rec1[col] == rec2[col] for col in duplicate_cols)
                    
                    if same_key:
                        # 构建结果记录
                        result = {
                            '受试者ID': subj_id,
                            '表单': form_name,
                            '记录ID_1': rec1[recid_col],
                            '记录ID_2': rec2[recid_col]
                        }
                        
                        # 如果提供了访视列，添加到结果中（两个记录的访视）
                        if visit_col:
                            result[f'{visit_col}_1'] = rec1[visit_col]
                            result[f'{visit_col}_2'] = rec2[visit_col]
                        
                        # 如果提供了日期列，添加到结果中
                        if start_date_col:
                            result[start_date_col] = rec1[start_date_col]
                        if end_date_col:
                            result[end_date_col] = rec1[end_date_col]
                        
                        # 添加重复字段的值（只显示一次）
                        for col in duplicate_cols:
                            result[col] = rec1[col]
                        
                        # 最后添加质疑文本
                        result['质疑文本'] = f"{description}记录，请核实。"
                        
                        results.append(result)
    
    # 如果找到重复记录，转换为DataFrame
    if results:
        # 确保列的顺序正确
        df_out = pd.DataFrame(results)[result_cols]
        return df_out
    else:
        # 如果没有找到重复记录，返回空DataFrame但包含所有列
        return results_df
    
    
    

def check_cross_form_duplicates(df, duplicate_cols, subject_id_col=SUBJID, 
                                recid_x_col='记录ID_x', recid_y_col='记录ID_y',
                                start_date_col1=None, end_date_col1=None, 
                                start_date_col2=None, end_date_col2=None, 
                                description="重复记录"):
    """
    跨表单重复记录检查函数
    
    参数:
        df: 要检查的数据框（通常是两个表单合并后的结果）
        duplicate_cols: 用于判断重复的列名列表
        subject_id_col: 受试者ID列名，默认为SUBJID
        recid_x_col: 第一个表单的记录ID列名，默认为'记录ID_x'
        recid_y_col: 第二个表单的记录ID列名，默认为'记录ID_y'
        start_date_col1: 第一个表单的开始日期列名，可选
        end_date_col1: 第一个表单的结束日期列名，可选
        start_date_col2: 第二个表单的开始日期列名，可选
        end_date_col2: 第二个表单的结束日期列名，可选
        description: 检查描述，用于输出
        
    返回:
        包含重复记录信息的数据框，如果没有重复则返回空数据框但包含所有列
    """
    
    # 获取表单名称列
    form_cols = ['表名称_x', '表名称_y']
    # 创建空结果DataFrame，包含所有需要的列，质疑文本放在最后
    result_cols = ['受试者ID', '表单1', '记录ID_1']
    
    # 如果提供了日期列，添加到结果中（第一个表单的日期）
    if start_date_col1:
        result_cols.append(start_date_col1)
    if end_date_col1:
        result_cols.append(end_date_col1)
    
    result_cols.extend(['表单2', '记录ID_2'])
    
    # 如果提供了日期列，添加到结果中（第二个表单的日期）
    if start_date_col2:
        result_cols.append(start_date_col2)
    if end_date_col2:
        result_cols.append(end_date_col2)
    
    result_cols = result_cols + duplicate_cols + ['质疑文本']
    results_df = pd.DataFrame(columns=result_cols)
    
    # 确保检查列存在
    missing_cols = [col for col in duplicate_cols if col not in df.columns]
    if missing_cols:
        print(f"警告: 以下列不存在于数据中: {missing_cols}")
        return results_df
    
    # 确保记录ID列存在
    for recid_col in [recid_x_col, recid_y_col]:
        if recid_col not in df.columns:
            print(f"警告: {recid_col}列不存在于数据中，无法准确定位记录")
            return results_df
    
    # 按受试者分组检查
    results = []
    
    for subj_id, subj_df in df.groupby(subject_id_col):
        # 检查重复记录
        duplicated = subj_df.duplicated(subset=duplicate_cols, keep=False)
        dup_records = subj_df[duplicated]
        
        if dup_records.empty:
            continue  # 该受试者没有重复记录，继续下一个
        
        # 如果提供日期列，进一步检查日期重叠
        if start_date_col1 and start_date_col2 and end_date_col1 and end_date_col2 and start_date_col1 in df.columns and end_date_col1 in df.columns and start_date_col2 in df.columns and end_date_col2 in df.columns:
            # 检查日期重叠
            overlap_records = []
            for i in range(len(dup_records)):
                for j in range(i+1, len(dup_records)):
                    rec1 = dup_records.iloc[i]
                    rec2 = dup_records.iloc[j]
                    
                    # 检查是否为同一记录
                    if rec1[recid_x_col] == rec2[recid_y_col]:
                        continue  # 跳过同一记录
                        
                    # 检查关键字段是否相同
                    same_key = all(rec1[col] == rec2[col] for col in duplicate_cols)
                    
                    if same_key:
                        # 检查日期重叠
                        try:
                            start1 = UNKtoMinDate(rec1[start_date_col1])
                            end1 = UNKtoMaxDate(rec1[end_date_col1])
                            start2 = UNKtoMinDate(rec2[start_date_col2])
                            end2 = UNKtoMaxDate(rec2[end_date_col2])
                            
                            if not (end1 < start2 or end2 < start1):  # 日期有重叠
                                # 构建结果记录
                                result = {
                                    '受试者ID': subj_id,
                                    '表单1': rec1[form_cols[0]] if form_cols[0] in rec1 and rec1[form_cols[0]] else '',
                                    '记录ID_1': rec1[recid_x_col],
                                    '表单2': rec2[form_cols[1]] if form_cols[1] in rec2 and rec2[form_cols[1]] else '',
                                    '记录ID_2': rec2[recid_y_col]
                                }
                                
                                # 如果提供了日期列，添加到结果中
                                if start_date_col1:
                                    result[start_date_col1] = rec1[start_date_col1]
                                if end_date_col1:
                                    result[end_date_col1] = rec1[end_date_col1]
                                if start_date_col2:
                                    result[start_date_col2] = rec2[start_date_col2]
                                if end_date_col2:
                                    result[end_date_col2] = rec2[end_date_col2]
                                
                                # 添加重复字段的值（只显示一次，因为两条记录中这些字段值相同）
                                for col in duplicate_cols:
                                    result[col] = rec1[col]
                                
                                # 最后添加质疑文本
                                result['质疑文本'] = f"{description}记录，请核实。"
                                
                                overlap_records.append(result)
                        except Exception as e:
                            print(f"日期处理错误: {e}")
                            # 如果日期处理出错，仅检查关键字段相同
                            result = {
                                '受试者ID': subj_id,
                                '表单1': rec1[form_cols[0]] if form_cols[0] in rec1 and rec1[form_cols[0]] else '',
                                '记录ID_1': rec1[recid_x_col],
                                '表单2': rec2[form_cols[1]] if form_cols[1] in rec2 and rec2[form_cols[1]] else '',
                                '记录ID_2': rec2[recid_y_col]
                            }
                            
                            # 如果提供了日期列，添加到结果中
                            if start_date_col1:
                                result[start_date_col1] = rec1[start_date_col1]
                            if end_date_col1:
                                result[end_date_col1] = rec1[end_date_col1]
                            if start_date_col2:
                                result[start_date_col2] = rec2[start_date_col2]
                            if end_date_col2:
                                result[end_date_col2] = rec2[end_date_col2]
                            
                            # 添加重复字段的值（只显示一次）
                            for col in duplicate_cols:
                                result[col] = rec1[col]
                            
                            # 最后添加质疑文本
                            result['质疑文本'] = f"{description}记录，请核实。"
                            
                            overlap_records.append(result)
            
            if overlap_records:
                results.extend(overlap_records)
        else:
            # 如果没有提供日期列或日期列不存在，仅检查关键字段相同
            for i in range(len(dup_records)):
                for j in range(i+1, len(dup_records)):
                    rec1 = dup_records.iloc[i]
                    rec2 = dup_records.iloc[j]
                    
                    # 检查关键相同字段
                    same_key = all(rec1[col] == rec2[col] for col in duplicate_cols)
                    
                    if same_key:
                        # 构建结果记录
                        result = {
                            '受试者ID': subj_id,
                            '表单1': rec1[form_cols[0]] if form_cols[0] in rec1 and rec1[form_cols[0]] else '',
                            '记录ID_1': rec1[recid_x_col],
                            '表单2': rec2[form_cols[1]] if form_cols[1] in rec2 and rec2[form_cols[1]] else '',
                            '记录ID_2': rec2[recid_y_col]
                        }
                        
                        # 如果提供了日期列，添加到结果中
                        if start_date_col1:
                            result[start_date_col1] = rec1[start_date_col1]
                        if end_date_col1:
                            result[end_date_col1] = rec1[end_date_col1]
                        if start_date_col2:
                            result[start_date_col2] = rec2[start_date_col2]
                        if end_date_col2:
                            result[end_date_col2] = rec2[end_date_col2]
                        
                        # 添加重复字段的值（只显示一次）
                        for col in duplicate_cols:
                            result[col] = rec1[col]
                        
                        # 最后添加质疑文本
                        result['质疑文本'] = f"{description}记录，请核实。"
                        
                        results.append(result)
    
    # 如果找到重复记录，转换为DataFrame
    if results:
        df_out = pd.DataFrame(results)[result_cols]
        df_out = df_out.drop_duplicates()
        df_out = df_out[df_out['表单2'].notna()]
        return df_out
    else:
        # 如果没有找到重复记录，返回空DataFrame但包含所有列
        return results_df