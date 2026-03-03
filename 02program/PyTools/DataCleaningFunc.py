import pandas as pd
import numpy as np
import re

SUBJID = '受试者代码'
SITEID = '中心编号'
SITENM = '中心名称'
VISIT = '访视名称'
FORMNM = '表名称'
MODULEMN = '模块名称'
RECREP = '序号' 
RECID = '记录ID'

VISTPT = '访视' # 百奥知系统中，访视时间点通常取名为'访视'
RECREP1 = '序号.1' # 百奥知的AE或CM多记录存在父子记录关系，该常量用来表示子序号

LBTEST = "检查项目"
LBDAT = '采样日期'

AETERM = '不良事件名称'

def StrtoInt(value):
    """Convert string to integer except illegal values or missing value."""
    if isinstance(value, str) and value.isdigit():
        return int(value)
    else:
        return pd.NA
    
def DateInterval(d1, d2, isdf = True):
    """计算两个日期之间的天数差。
    参数:
        d1: 第一个日期，可以是单个日期字符串或DataFrame的列。
        d2: 第二个日期，可以是单个日期字符串或DataFrame的列。
        isdf: 如果为True，d1和d2是DataFrame的列，返回Series；否则返回标量。

    返回:
        如果isdf=True，返回一个Series；否则返回一个整数或nan。
    示例：
    df = pd.DataFrame({
    'date1': ['2023-01-03', '2023-01-09'],
    'date2': ['2023-01-01', '2023-01-10']
    })

    df['interval'] = DateInterval(df['date1'], df['date2'])
    """
    d1 = pd.to_datetime(d1, errors='coerce')
    d2 = pd.to_datetime(d2, errors='coerce')
    if isdf:
        dif = (d1 - d2).dt.days
    else:
        dif = (d1 - d2).days
    return dif
    
def UNKtoMaxDate(dt):
    """dt:日期字符串，格式为yyyy-mm-dd。
    对dt进行日期转换，但月份为uk时，替换为12月；当日为uk时，替换为当月最后一天。如2025-uk-01替换为2025-12-31；2025-12-uk替换为2025-12-31。
    """
    try:
        # 将dt中的所有字母替换为大写字母
        dt = dt.upper()
        if 'UK' in dt:
            # 若年份为UK，返回pd.NA
            if 'UK' in dt[:4]:
                return pd.NA
            # 若月份为UK。将UK替换为12
            elif 'UK' in dt[5:7]:
                year = int(dt[:4])
                day = int(dt[8:]) if dt[8:] != 'UK' else pd.Timestamp(f'{year}-12').days_in_month
                return f"{year}-12-{day:02d}"
            # 若日期为UK，将UK替换为当月最后一天
            elif 'UK' in dt[8:]:
                year = int(dt[:4])
                month = int(dt[5:7])
                last_day = pd.Timestamp(f'{year}-{month:02d}').days_in_month
                return f"{year}-{month:02d}-{last_day}"
            else:
                return pd.NA
    except:
        dt = '2100-12-31'
    return dt

def UNKtoMinDate(dt):
    """dt:日期字符串，格式为yyyy-mm-dd。
    对dt进行日期转换，但月份为uk时，替换为1月；当日为uk时，替换为当月的第一天。如2025-uk-01替换为2025-01-01；2025-12-uk替换为2025-12-01。
    """
    try:
        # 将dt中的所有字母替换为大写字母
        dt = dt.upper()
        if 'UK' in dt:
            # 若年份为UK，返回pd.NA
            if 'UK' in dt[:4]:
                return pd.NA
            # 若月份为UK，将UK替换为01
            elif 'UK' in dt[5:7]:
                year = int(dt[:4])
                day = int(dt[8:]) if dt[8:] != 'UK' else 1
                return f"{year}-01-{day:02d}"
            # 若日期为UK，将UK替换为01
            elif 'UK' in dt[8:]:
                year = int(dt[:4])
                month = int(dt[5:7])
                return f"{year}-{month:02d}-01"
            else:
                return pd.NA
    except:
        dt = '1970-01-01'
    return dt

def UNKDateInterval(start, end):
    """返回end-start的天数，在遇到日期包含UK的情况时做最大或最小转换。默认情况下start使用UNKtoMaxDate处理，end使用UNKtoMinDate处理。
    start:开始日期字符串，格式为yyyy-mm-dd。
    end:结束日期字符串，格式为yyyy-mm-dd。
    """
    start = UNKtoMinDate(start)
    start = UNKtoMaxDate(start)
    end = UNKtoMinDate(end)
    end = UNKtoMaxDate(end)
    try:
        return (pd.to_datetime(end) - pd.to_datetime(start)).days
    except ValueError as e:
        raise ValueError(f"Invalid date format: {start} or {end}")
    
def shift_days(df, date_column, shift_value, new_column):
    """
    This function shifts the dates in a DataFrame by a specific number of days and stores the result in a new column.
    The number of days is determined by 'shift_value'.
    If 'shift_value' is a string, it is treated as a column name.
    If 'shift_value' is an integer, it is treated as a constant shift value.
    Positive values will shift the dates forward, and negative values will shift the dates backward.
    """
    df[date_column] = pd.to_datetime(df[date_column], errors='coerce')
    if isinstance(shift_value, str):  # shift_value is a column name
        df[new_column] = df.apply(
            lambda row: (row[date_column] + pd.to_timedelta(row[shift_value], unit='D')).date()
            if pd.notna(row[date_column]) and pd.notna(row[shift_value])
            else pd.NA
            , axis=1)
    else:  # shift_value is a constant shift value
        df[new_column] = df[date_column] + pd.DateOffset(days=shift_value)
        df[new_column] = df.apply(lambda row: (row[date_column] + pd.DateOffset(days=shift_value)).date()
                                  if pd.notna(row[date_column])
                                  else pd.NA
                                  , axis=1)
    return df
    
def lab_event(df_lbtests, flag = 'IsCS'):
    """遍历LB表单中所有受试者以及检查项的临床意义，找出所有 异常有意义-正常 的时间段数据
       df_lbtests: 实验室检查表单，包含SUBJID,MODULEMN,LBTEST,VISIT,LBDAT,LBCS(临床意义)
       flag: 在传入df_lbtests之前，必须先创建名为'IsCS'的列，当临床意义=异常有意义时为1，否则为0
    """
    df_lbtests['正常或异常无临床意义的访视'], df_lbtests['正常或异常无临床意义的检查日期'] = pd.NA, pd.NA
    iter_list = [(subjid, item) for subjid in df_lbtests[SUBJID].drop_duplicates() for item in df_lbtests[LBTEST].drop_duplicates()]
    dfs = []
    
    for (subjid, item) in iter_list:
        df = df_lbtests[(df_lbtests[SUBJID]==subjid) & (df_lbtests[LBTEST]==item)]
        df = df.sort_values(by=[SUBJID,LBDAT])
        df = df.reset_index(drop=True)
        lst = df[flag].to_list() # 将df中所有isCS的值转化为列表，方便后续进行判断
        brkpt = 0
        start_ends = []
        # 遍历lst，若i位置的值为1，记录该位置为start。检查i+1时的值，为1则继续往下检索，为0则记录i+1的值为end。
        for i in range(len(lst)):
            if brkpt != 0 and i <= brkpt:
                continue
            if lst[i] == 1:
                start_end = []
                start_end.append(i)
                if i+1 < len(lst):
                    while i+1<len(lst) and lst[i+1] == 1:
                        i += 1
                    if i+1 != len(lst):# 若循环到最后都没有找到0，则不记录
                        start_end.append(i+1)
                    brkpt = i+1
                start_ends.append(start_end)
           
        # 遍历start_ends，根据start，end的索引位置进行赋值 
        for start_end_ in start_ends:
            if len(start_end_) == 2:
                df.at[start_end_[0], '正常或异常无临床意义的访视'] = df.at[start_end_[1], '访视名称']
                df.at[start_end_[0], '正常或异常无临床意义的检查日期'] = df.at[start_end_[1], '采样日期']

        idxes = [idx[0] for idx in start_ends]
        df = df[df.index.isin(idxes)]
        
        dfs.append(df)
                
    df_out = pd.concat(dfs)
    df_out.rename(columns={
        "访视名称":"异常有临床意义的访视",
        "采样日期":"异常有临床意义的检查日期",
    }, inplace=True)
    df_out.drop(columns=flag, inplace=True)
    return df_out
    
def visits_info_df(missingVisits_infos):
    missingVisits_infos = [mv.data_arr() for mv in missingVisits_infos]
    visits_df = pd.DataFrame(missingVisits_infos, columns=['访视名称','循环访视','基线访视','Interval']) 
    visits_df['循环访视'] = visits_df['循环访视'].str.split(',')
    visits_df = visits_df.explode('循环访视').reset_index(drop=True) 
    visits_df['访视名称'] = np.where(pd.notna(visits_df['循环访视']), visits_df['循环访视'], visits_df['访视名称']) 
    return visits_df

from dataclasses import dataclass
import numpy as np
@dataclass
class MissingVisits():
    """
    属性: 
        visit: 访视名称，从数据库定义文件中复制 \n
        loop_visit: 循环访视名称列表，从数据库定义文件中复制。若不适用，使用 pd.NA \n
        base_visit: 基线访视名称，作为参考点。若不适用，使用 pd.NA \n
        Interval: 相对于基线访视的时间间隔（以天为单位）\n
    """
    visit: str
    loop_visit: str
    base_visit: str
    Interval: int

    def data_arr(self):
        return [
            self.visit,
            self.loop_visit,
            self.base_visit,
            self.Interval
            ]  
    
def visits_info_df(missingVisits_infos):
    missingVisits_infos = [mv.data_arr() for mv in missingVisits_infos]
    visits_df = pd.DataFrame(missingVisits_infos, columns=['访视名称','循环访视','基线访视','Interval']) 
    visits_df['循环访视'] = visits_df['循环访视'].str.split(',')
    visits_df = visits_df.explode('循环访视').reset_index(drop=True) 
    visits_df['访视名称'] = np.where(pd.notna(visits_df['循环访视']), visits_df['循环访视'], visits_df['访视名称']) 
    return visits_df

def cucal_SAEs(dfs, formnm, sae_field, yn):
    """
    由于每个项目的SAE不一定在AE里收集，字段名称以及字段值也可能有差异，故这部分数据还需要根据实际情况有所修改
    """
    try:
        sae = dfs[formnm][[SITEID,SUBJID,sae_field]]
    except:
        print(f'未找到{formnm}表单')
        return None
    try:
        SAE_subjs = sae[sae[sae_field]==yn].drop_duplicates().groupby('中心编号').size().reset_index(name = 'SAE受试者数')
        SAE_events = sae[sae[sae_field]==yn].groupby('中心编号').size().reset_index(name = 'SAE条数')
        return SAE_subjs,SAE_events
    except:
        print(f'{formnm}中未找到名称为{yn}的字段')
        return None

def extract_aeno(str):
    """
    提取AE编号 格式  AE1@@AE2@@AE3##AENO1##AENO2##AENO3
    @param str: str
    @return: list

    """
    AENOs = []
    try:
        aenos = str.split('@@')
        for aeno in aenos:
            aeno = aeno.split('##')[0]
            AENOs.append(aeno)
        return AENOs
    except:
        return pd.NA
    
def df_explode_aenos(df, aeno_field_name='相关AE详述', new_column='AENO'):
    df[new_column] = df[aeno_field_name].apply(lambda x: extract_aeno(x))
    return df.explode(new_column, ignore_index=True)

def collect_date_fields(
    forms_dict=None,
    subject_col=SUBJID,       # 已赋值，如 '受试者代码'
    visit_col=VISIT,          # 已赋值，如 '访视名称'
    form_col=FORMNM,          # 已赋值，如 '表名称'
    date_keywords=None
):
    """
    从传入的 DataFrame 字典中提取所有日期字段，合并成长格式 DataFrame。
    
    参数：
    - forms_dict: dict or None
        键为表单自定义名称（建议用大写简码，如 'AE'、'CM' 等），值为对应的 DataFrame。
        示例：{'AE': ae, 'CM': cm, 'MH': mh, 'LB': lb}
        如果为 None，则返回空 DataFrame。
    - subject_col: str, default SUBJID (已定义为 '受试者代码')
        受试者编号列名
    - visit_col: str, default VISIT (已定义为 '访视名称')
        访视列名（如果表单中不存在会自动忽略）
    - form_col: str, default FORMNM (已定义为 '表名称')
        表单内部的表名称列（如有）
    - date_keywords: list of str or None
        用于匹配日期字段的关键词列表，默认包含常见中英文日期命名。
    
    返回：
    - pd.DataFrame 长格式，列包括：
        受试者代码, 访视名称 (可选), FORM, DATE_FIELD, DATE_VALUE, DATE_VALUE_PARSED
    """
    if date_keywords is None:
        date_keywords = [
            '日期', '日期/', '日期（', '日期_', '日期.', 
            'date', 'Date', 'DATE',
            '开始日期', '结束日期', '确诊日期', '采样日期', '检查日期',
            '评分日期', '治疗结束日期', '转归日期', '知情同意日期',
            '出生日期', '随机日期', '入组日期', '筛查日期', '访视日期'
        ]
    
    pattern = '|'.join([re.escape(k) for k in date_keywords])
    regex = re.compile(pattern)
    
    results = []
    
    if forms_dict is None or not forms_dict:
        print("未传入任何表单 DataFrame，返回空表。")
        return pd.DataFrame(columns=[subject_col, visit_col, 'FORM', 'DATE_FIELD', 'DATE_VALUE'])
    
    for form_name, df in forms_dict.items():
        if not isinstance(df, pd.DataFrame):
            print(f"警告：{form_name} 不是 DataFrame，已跳过。")
            continue
        
        if df.empty:
            continue
        
        if subject_col not in df.columns:
            print(f"警告：表单 {form_name} 中未找到受试者列 '{subject_col}'，已跳过。")
            continue
        
        # 获取表单标识：优先使用表内的 FORMNM（表名称）列，否则使用字典 key
        if form_col in df.columns and df[form_col].notna().any():
            form_series = df[form_col].astype(str)
        else:
            form_series = pd.Series(form_name, index=df.index)
        
        # 识别日期字段
        date_cols = [col for col in df.columns if regex.search(col)]
        
        if not date_cols:
            continue  # 该表单无日期字段
        
        # 需要保留的列
        cols_to_keep = [subject_col]
        if visit_col in df.columns:
            cols_to_keep.append(visit_col)
        cols_to_keep += date_cols
        
        sub_df = df[cols_to_keep].copy()
        sub_df['__FORM__'] = form_series
        
        # melt 成长格式
        id_vars = [subject_col, '__FORM__']
        if visit_col in sub_df.columns:
            id_vars.insert(1, visit_col)
        
        melted = pd.melt(
            sub_df,
            id_vars=id_vars,
            value_vars=date_cols,
            var_name='DATE_FIELD',
            value_name='DATE_VALUE'
        )
        
        melted = melted.rename(columns={'__FORM__': FORMNM})
        
        # 去除空日期值
        melted = melted[
            melted['DATE_VALUE'].notna() & 
            (melted['DATE_VALUE'].astype(str).str.strip() != '')
        ].copy()
        
        results.append(melted)
    
    if not results:
        print("所有表单中均未找到符合条件的日期字段。")
        return pd.DataFrame(columns=[subject_col, visit_col, FORMNM, 'DATE_FIELD', 'DATE_VALUE'])
    
    final_df = pd.concat(results, ignore_index=True)
    
    # 列顺序
    cols_order = [subject_col]
    if visit_col in final_df.columns:
        cols_order.append(visit_col)
    cols_order += [FORMNM, 'DATE_FIELD', 'DATE_VALUE']
    final_df = final_df[cols_order]
    
    
    print(f"成功提取 {len(final_df)} 条日期记录，"
          f"涉及 {final_df[FORMNM].nunique()} 个表单。")
    
    return final_df