# %% [markdown]
# # MA-DLBCL-II-004 数据清理程序
#
# **程序说明**: 基于spec规范自动生成的核查程序
#
# **生成日期**: 2026-03-03

# %%
"""程序头：内容基本框架代码无需更改，根据实际情况调整文件路径即可"""

import pandas as pd
import re
import os
from functools import reduce
import numpy as np
from datetime import datetime, timedelta
import sys

# 添加PyTools路径
sys.path.append(r'd:\Users\jiand\Desktop\项目文件夹\MA-DLBCL-II-004\02program')

from PyTools.Manage import *
from PyTools.xlStylesOut import write_excel
from PyTools.DataCleaningFunc import *
from PyTools.duplicate_checks import *

# 项目基本信息
PROJECT_NAME = "MA-DLBCL-II-004"
today = datetime.now().strftime('%Y%m%d')

# 输入相应的文件
datapath = r"d:\Users\jiand\Desktop\项目文件夹\MA-DLBCL-II-004\03rawdata\MA-DLBCL-II-004_PRO_Excel数据集_20260210102558.xlsx"
datafile = pd.ExcelFile(datapath)

# 读取EDC数据集
print("正在读取数据集...")
for sheet in datafile.sheet_names:
    # 提取最后一个下划线后的内容
    if '_' in sheet:
        var_name = sheet.split('_')[-1].lower()  # 获取最后一个下划线后的内容并转为小写
        
        # 检查是否为合法的Python变量名（仅包含字母、数字和下划线，且不以数字开头）
        if var_name.isidentifier() and not var_name[0].isdigit():
            globals()[var_name] = pd.read_excel(datafile, sheet_name=sheet, dtype=str, skiprows=1)
            print(f"  {var_name}: {sheet}")
        else:
            print(f"Warning: '{var_name}' is not a valid variable name for sheet: {sheet}")
    else:
        print(f"Warning: No underscore found in sheet name: {sheet}")

raw_dfs = {sheet:pd.read_excel(datafile,sheet_name=sheet,dtype=str,skiprows=1) for sheet in datafile.sheet_names}

# 读取编码文件（如有需要）
# codepath = r"\03rawdata\编码文件.xlsx"
# codefile = pd.ExcelFile(codepath)
# 
# try:
#     sheet = '编码结果'
#     code = pd.read_excel(codefile,sheet_name=sheet,dtype=str)
# except:
#     raise NameError(f'{sheet} not found in {codefile}')
# 
# # 整合编码结果
# ae = pd.merge(ae, code[[SUBJID,FORMNM,'编号','PT_TERM']], how='left', left_on=[SUBJID,FORMNM,RECID], right_on=[SUBJID,FORMNM,'编号'])
# mh = pd.merge(mh, code[[SUBJID,FORMNM,'编号','PT_TERM']], how='left', left_on=[SUBJID,FORMNM,RECID], right_on=[SUBJID,FORMNM,'编号'])
# cm = pd.merge(cm, code[[SUBJID,FORMNM,'编号','PT_TERM']], how='left', left_on=[SUBJID,FORMNM,RECID], right_on=[SUBJID,FORMNM,'编号'])

# %%
"""
程序体：每个核查要列出具体的核查编号、数据点、核查逻辑描述和质疑描述。最终生成的dataframe的命名约定为df_out_<核查编号>
"""

# ============================================================================
# 重复记录核查
# ============================================================================

# AE_SAS_01
# DATA POINT: [共同页]-[不良事件]-[不良事件名称/开始日期/CTCAE分级]
# Description: 不良事件名称的编码PT/开始日期/CTCAE分级完全相同
# Query: 重复的不良事件记录，请核实。
df = ae[[SUBJID,FORMNM,RECID,'不良事件名称','开始时间','CTCAE分级']]
df_out_AE_SAS_01 = check_duplicate_records(
    df=df,
    duplicate_cols=['不良事件名称','开始时间','CTCAE分级'],
    description='重复的不良事件记录',
)

# %%

# CM_SAS_01
# DATA POINT: [共同页]-[合并用药]-[药物名称/开始日期]
# Description: 药物名称/开始日期完全相同
# Query: 重复的合并用药记录，请核实
df = cm[[SUBJID,FORMNM,RECID,'药物名称','开始日期']]
df_out_CM_SAS_01 = check_duplicate_records(
    df=df,
    duplicate_cols=['药物名称','开始日期'],
    description='重复的合并用药记录',
)

# %%

# ECG_SAS_01
# DATA POINT: [ALL]-[12导联心电图]-[检查日期/检查结果]
# Description: 检查日期/检查结果完全相同
# Query: 重复的检查记录，请核实。
df = eg[[SUBJID,FORMNM,VISIT,RECID,'检查日期','临床意义']]
df_out_ECG_SAS_01 = check_duplicate_records(
    df=df,
    duplicate_cols=['检查日期','临床意义'],
    description='重复的检查记录',
)

# %%

# ECHO_SAS_01
# DATA POINT: [ALL]-[超声心动图]-[检查日期/左室射血分数]
# Description: 检查日期/左室射血分数完全相同
# Query: 重复的检查记录，请核实。
df = ucg[[SUBJID,FORMNM,VISIT,RECID,'检查日期','LVEF']]
df_out_ECHO_SAS_01 = check_duplicate_records(
    df=df,
    duplicate_cols=['检查日期','LVEF'],
    description='重复的检查记录',
)

# %%

# ECOG_SAS_01
# DATA POINT: [ALL]-[ECOG评分]-[评分日期/ECOG评分分值]
# Description: 评分日期/ECOG评分分值完全相同
# Query: 重复的检查记录，请核实。
df = ecog[[SUBJID,FORMNM,VISIT,RECID,'评分日期','ECOG评分分值']]
df_out_ECOG_SAS_01 = check_duplicate_records(
    df=df,
    duplicate_cols=['评分日期','ECOG评分分值'],
    description='重复的检查记录',
)

# %%

# HBV_SAS_01
# DATA POINT: [ALL]-[HBV-DNA定量]-[采样日期/指数/检测值/检查结果/检查情况/单位]
# Description: 采样日期/指数/检测值/检查结果/检查情况/单位完全相同
# Query: 重复的检查记录，请核实。
df = xho[xho['模块名称']=='HBV-DNA定量'][[SUBJID,FORMNM,VISIT,RECID,'检查项目','检查情况','检查结果','单位']]
df_out_HBV_SAS_01 = check_duplicate_records(
    df=df,
    duplicate_cols=['检查项目','检查情况','检查结果','单位'],
    description='重复的检查记录',
)

# %%

# HCV_SAS_01
# DATA POINT: [ALL]-[HCV-RNA定量]-[采样日期/指数/检测值/检查结果/检查情况/单位]
# Description: 采样日期/指数/检测值/检查结果/检查情况/单位完全相同
# Query: 重复的检查记录，请核实。
df = xho[xho['模块名称']=='HCV-RNA定量'][[SUBJID,FORMNM,VISIT,RECID,'检查项目','检查情况','检查结果','单位']]
df_out_HCV_SAS_01 = check_duplicate_records(
    df=df,
    duplicate_cols=['检查项目','检查情况','检查结果','单位'],
    description='重复的检查记录',
)

# %%

# LBA_SAS_01
# DATA POINT: [ALL]-[血常规]-[采样日期/检查结果]
# Description: 采样日期/检查结果完全相同
# Query: 重复的检查记录，请核实。
df = lb[lb['模块名称']=='血常规'][[SUBJID,FORMNM,VISIT,RECID,'采样日期','检查结果']]
df_out_LBA_SAS_01 = check_duplicate_records(
    df=df,
    duplicate_cols=['采样日期','检查结果'],
    description='重复的检查记录',
)

# %%

# LBB_SAS_01
# DATA POINT: [ALL]-[血生化]-[采样日期/检查结果]
# Description: 采样日期/检查结果完全相同
# Query: 重复的检查记录，请核实。
df = lb[lb['模块名称']=='血生化'][[SUBJID,FORMNM,VISIT,RECID,'采样日期','检查结果']]
df_out_LBB_SAS_01 = check_duplicate_records(
    df=df,
    duplicate_cols=['采样日期','检查结果'],
    description='重复的检查记录',
)

# %%

# LBC_SAS_01
# DATA POINT: [ALL]-[尿常规]-[采样日期/检查结果]
# Description: 采样日期/检查结果完全相同
# Query: 重复的检查记录，请核实。
df = lb[lb['模块名称']=='尿常规'][[SUBJID,FORMNM,VISIT,RECID,'采样日期','检查结果']]
df_out_LBC_SAS_01 = check_duplicate_records(
    df=df,
    duplicate_cols=['采样日期','检查结果'],
    description='重复的检查记录',
)

# %%

# LBD_SAS_01
# DATA POINT: [ALL]-[24h尿蛋白定量]-[采样日期/检查结果]
# Description: 采样日期/检查结果完全相同
# Query: 重复的检查记录，请核实。
df = lb[lb['模块名称']=='24h尿蛋白定量'][[SUBJID,FORMNM,VISIT,RECID,'采样日期','检查结果']]
df_out_LBD_SAS_01 = check_duplicate_records(
    df=df,
    duplicate_cols=['采样日期','检查结果'],
    description='重复的检查记录',
)

# %%

# LBE_SAS_01
# DATA POINT: [ALL]-[大便常规]-[采样日期/检查结果]
# Description: 采样日期/检查结果完全相同
# Query: 重复的检查记录，请核实。
df = lb[lb['模块名称']=='大便常规'][[SUBJID,FORMNM,VISIT,RECID,'采样日期','检查结果']]
df_out_LBE_SAS_01 = check_duplicate_records(
    df=df,
    duplicate_cols=['采样日期','检查结果'],
    description='重复的检查记录',
)

# %%

# LBF_SAS_01
# DATA POINT: [ALL]-[血脂肪酶]-[采样日期/检查结果]
# Description: 采样日期/检查结果完全相同
# Query: 重复的检查记录，请核实。
df = lb[lb['模块名称']=='血脂肪酶'][[SUBJID,FORMNM,VISIT,RECID,'采样日期','检查结果']]
df_out_LBF_SAS_01 = check_duplicate_records(
    df=df,
    duplicate_cols=['采样日期','检查结果'],
    description='重复的检查记录',
)

# %%

# LBG_SAS_01
# DATA POINT: [ALL]-[凝血功能]-[采样日期/检查结果]
# Description: 采样日期/检查结果完全相同
# Query: 重复的检查记录，请核实。
df = lb[lb['模块名称']=='凝血功能'][[SUBJID,FORMNM,VISIT,RECID,'采样日期','检查结果']]
df_out_LBG_SAS_01 = check_duplicate_records(
    df=df,
    duplicate_cols=['采样日期','检查结果'],
    description='重复的检查记录',
)

# %%

# LBH_SAS_01
# DATA POINT: [ALL]-[甲状腺功能]-[采样日期/检查结果]
# Description: 采样日期/检查结果完全相同
# Query: 重复的检查记录，请核实。
df = lb[lb['模块名称']=='甲状腺功能'][[SUBJID,FORMNM,VISIT,RECID,'采样日期','检查结果']]
df_out_LBH_SAS_01 = check_duplicate_records(
    df=df,
    duplicate_cols=['采样日期','检查结果'],
    description='重复的检查记录',
)

# %%

# LBJ_SAS_01
# DATA POINT: [ALL]-[心肌酶谱]-[采样日期/检查结果]
# Description: 采样日期/检查结果完全相同
# Query: 重复的检查记录，请核实。
df = lb[lb['模块名称']=='心肌酶谱'][[SUBJID,FORMNM,VISIT,RECID,'采样日期','检查结果']]
df_out_LBJ_SAS_01 = check_duplicate_records(
    df=df,
    duplicate_cols=['采样日期','检查结果'],
    description='重复的检查记录',
)

# %%

# LBK_SAS_01
# DATA POINT: [ALL]-[血淀粉酶]-[采样日期/检查结果]
# Description: 采样日期/检查结果完全相同
# Query: 重复的检查记录，请核实。
df = lb[lb['模块名称']=='血淀粉酶'][[SUBJID,FORMNM,VISIT,RECID,'采样日期','检查结果']]
df_out_LBK_SAS_01 = check_duplicate_records(
    df=df,
    duplicate_cols=['采样日期','检查结果'],
    description='重复的检查记录',
)

# %%

# LBL_SAS_01
# DATA POINT: [ALL]-[血沉]-[采样日期/检查结果]
# Description: 采样日期/检查结果完全相同
# Query: 重复的检查记录，请核实。
df = lb[lb['模块名称']=='血沉'][[SUBJID,FORMNM,VISIT,RECID,'采样日期','检查结果']]
df_out_LBL_SAS_01 = check_duplicate_records(
    df=df,
    duplicate_cols=['采样日期','检查结果'],
    description='重复的检查记录',
)

# %%

# LBM_SAS_01
# DATA POINT: [ALL]-[β2微球蛋白]-[采样日期/检查结果]
# Description: 采样日期/检查结果完全相同
# Query: 重复的检查记录，请核实。
df = lb[lb['模块名称']=='β2微球蛋白'][[SUBJID,FORMNM,VISIT,RECID,'采样日期','检查结果']]
df_out_LBM_SAS_01 = check_duplicate_records(
    df=df,
    duplicate_cols=['采样日期','检查结果'],
    description='重复的检查记录',
)

# %%

# MH_SAS_01
# DATA POINT: [筛选期]-[既往/现病史]-[疾病/症状名称/确诊/开始日期/结束日期]
# Description: 疾病/症状名称的编码PT相同，and确诊/开始日期和结束日期有重叠
# Query: 重复的既往病史记录，请核实。
df = mh[[SUBJID,FORMNM,RECID,'疾病/症状名称','确诊/开始日期','结束日期']]
df_out_MH_SAS_01 = check_duplicate_records(
    df=df,
    duplicate_cols=['疾病/症状名称'],
    description='重复的既往病史记录',
    start_date_col='确诊/开始日期',end_date_col='结束日期'
)

# %%

# PE_SAS_01
# DATA POINT: [ALL]-[体格检查]-[检查日期/检查结果/异常请描述]
# Description: 检查日期/检查结果/异常请描述完全相同
# Query: 重复的检查记录，请核实。
df = pe[[SUBJID,VISIT,RECID,'检查日期','检查项目','检查结果(Code Value)','异常请描述']]
df_out_PE_SAS_01 = check_duplicate_records(
    df=df,
    duplicate_cols=['检查日期','检查项目','检查结果(Code Value)','异常请描述'],
    description='重复的检查记录',
)

# %%

# VS_SAS_01
# DATA POINT: [ALL]-[生命体征]-[检查日期/体温/脉搏/呼吸频率/收缩压/舒张压]
# Description: 检查日期/体温/脉搏/呼吸频率/收缩压/舒张压完全相同
# Query: 重复的检查记录，请核实。
df = vs[[SUBJID,VISIT,RECID,'检查日期','体温','心率','呼吸频率','收缩压','舒张压']]
df_out_VS_SAS_01 = check_duplicate_records(
    df=df,
    duplicate_cols=['检查日期','体温','心率','呼吸频率','收缩压','舒张压'],
    description='重复的检查记录',
)

# %%

# WT_SAS_01
# DATA POINT: [ALL]-[体重]-[检查日期/体重]
# Description: 检查日期/体重完全相同
# Query: 重复的检查记录，请核实。
df = vs[[SUBJID,VISIT,RECID,'检查日期','体重']]
df_out_WT_SAS_01 = check_duplicate_records(
    df=df,
    duplicate_cols=['检查日期','体重'],
    description='重复的检查记录',
)

# %%

# HCG_SAS_01
# DATA POINT: [ALL]-[妊娠试验]-[采样日期/妊娠试验结果]
# Description: 采样日期/妊娠试验结果完全相同
# Query: 重复的检查记录，请核实。
df = hcg[[SUBJID,FORMNM,VISIT,RECID,'采样日期','检查结果']]
df_out_HCG_SAS_01 = check_duplicate_records(
    df=df,
    duplicate_cols=['采样日期','检查结果'],
    description='重复的检查记录',
)

# %%

# XH_SAS_01
# DATA POINT: [ALL]-[病毒学定性检查]-[采样日期/检查结果]
# Description: 采样日期/检查结果完全相同
# Query: 重复的检查记录，请核实。
df = xh[[SUBJID,FORMNM,VISIT,RECID,'采样日期','检查结果']]
df_out_XH_SAS_01 = check_duplicate_records(
    df=df,
    duplicate_cols=['采样日期','检查结果'],
    description='重复的检查记录',
)

# ============================================================================
# 跨表单一致性核查
# ============================================================================

# AE_SAS_02
# DATA POINT: [共同页]-[不良事件]-[不良事件名称] [共同页]-[不良事件]-[开始日期] [筛选期]-[既往/现病史]-[疾病/症状名称] [筛选期]-[既往/现病史]-[结束日期]
# Description: 既往/现病史的编码PT=不良事件名称的编码PT and 开始日期<=结束日期
# Query: 不良事件记录与既往病史重复，请核实。
df_primary = ae[[SUBJID,FORMNM,RECID,'不良事件名称','开始时间','结束日期']]
df_related = mh[[SUBJID,FORMNM,RECID,'疾病/症状名称','确诊/开始日期','结束日期']]
df = pd.merge(df_primary,df_related,how='left',on=[SUBJID])
df_out_AE_SAS_02 = check_cross_form_duplicates(df,
                            description='不良事件记录与既往病史重复',
                            duplicate_cols=['不良事件名称','疾病/症状名称'],
                            start_date_col1='开始时间',end_date_col1='结束日期',
                            start_date_col2='确诊/开始日期',end_date_col2='结束日期')

# ============================================================================
# 关联完整性核查
# ============================================================================

# AE_SAS_03
# DATA POINT: [共同页]-[不良事件]-[不良事件序号] [共同页]-[不良事件]-[不良事件名称] [共同页]-[不良事件]-[是否有合并用药治疗] [共同页]-[合并用药]-[相关AE详述]
# Description: 不良事件序号=n and 是否有合并用药治疗=是 and 相关AE详述均!=n
# Query: 不良事件序号n，"是否有合并用药治疗"选择"是"，合并用药中未见相关AE序号记录n的合并用药，请核实。
df_primary = ae[[SUBJID,RECID,'不良事件名称','是否有合并用药治疗']]
df_related = df_explode_aenos(cm[[SUBJID,'相关AE详述']])
df_out_AE_SAS_03 = df_primary
df_out_AE_SAS_03 = df_out_AE_SAS_03[df_out_AE_SAS_03['是否有合并用药治疗']=='是']
df_out_AE_SAS_03['质疑文本'] = ''
for idx, row in df_out_AE_SAS_03.iterrows():
    subjid = row[SUBJID]
    recid = row[RECID]
    aenos = df_related[df_related[SUBJID]==subjid]['AENO']
    if recid not in aenos:
        row['质疑文本'] = f'不良事件序号{recid}，"是否有合并用药治疗"选择"是"，合并用药中未见相关AE序号记录{recid}的合并用药，请核实。'
df_out_AE_SAS_03 = df_out_AE_SAS_03[df_out_AE_SAS_03['质疑文本']!='']

# %%

# CM_SAS_02
# DATA POINT: [共同页]-[不良事件]-[不良事件序号] [共同页]-[不良事件]-[不良事件名称] [共同页]-[不良事件]-[是否有合并用药治疗] [共同页]-[合并用药]-[相关AE详述]
# Description: 相关AE详述=n and 不良事件名称=n 是否有合并用药治疗=否
# Query: 合并用药中相关AE序号选择n，不良事件序号n的"是否有合并用药治疗"选择"否",请核实。
df_primary = df_explode_aenos(cm[[SUBJID,FORMNM,RECID,'相关AE详述']])
df_related = ae[[SUBJID,RECID,'不良事件名称','是否有合并用药治疗']]
df_out_CM_SAS_02 = pd.merge(df_primary, df_related, how='left', left_on=[SUBJID,'AENO'], right_on=[SUBJID,RECID])
df_out_CM_SAS_02['质疑文本'] = df_out_CM_SAS_02.apply(lambda x: f'合并用药中相关AE序号选择{x["AENO"]}，不良事件序号{x[RECID]}的"是否有合并用药治疗"选择"否",请核实。', axis=1)
df_out_CM_SAS_02 = df_out_CM_SAS_02[(df_out_CM_SAS_02['AENO'].notna())&(df_out_CM_SAS_02['是否有合并用药治疗']=='否')]
df_out_CM_SAS_02.drop(columns=['AENO'], inplace=True)

# %%

# CM_SAS_03
# DATA POINT: [共同页]-[合并用药]-[开始日期] [共同页]-[合并用药]-[用药原因] [共同页]-[合并用药]-[相关AE详述] [共同页]-[不良事件]-[不良事件序号] [共同页]-[不良事件]-[不良事件名称] [共同页]-[不良事件]-[开始日期]
# Description: 用药原因=不良事件 相关AE详述=n and 开始日期（合并用药）<开始日期（不良事件名称n）
# Query: 合并用药中用药原因是AE，合并用药开始日期早于对应AE的开始日期，请核实
df_primary = df_explode_aenos(cm[[SUBJID,FORMNM,RECID,'药物名称','开始日期','用药原因','相关AE详述']])
df_related = ae[[SUBJID,RECID,'不良事件名称','开始时间']]
df_out_CM_SAS_03 = pd.merge(df_primary, df_related, how='left', left_on=[SUBJID,'AENO'], right_on=[SUBJID,RECID])
df_out_CM_SAS_03 = df_out_CM_SAS_03[(df_out_CM_SAS_03['用药原因']=='不良事件')
                                    &(DateInterval(df_out_CM_SAS_03['开始日期_x'], df_out_CM_SAS_03['开始时间'])<0)]
df_out_CM_SAS_03['质疑文本'] = '合并用药中用药原因是AE，合并用药开始日期早于对应AE的开始日期，请核实'
df_out_CM_SAS_03.drop(columns=['AENO'], inplace=True)

# %%

# CM_SAS_04
# DATA POINT: [共同页]-[合并用药]-[开始日期] [共同页]-[合并用药]-[用药原因] [共同页]-[合并用药]-[相关既往病史详述] [筛选期]-[既往/现病史]-[既往病史序号] [筛选期]-[既往/现病史]-[疾病/症状名称] [筛选期]-[既往/现病史]-[开始日期]
# Description: 用药原因=既往病史 相关既往病史详述=n and 开始日期（合并用药）<开始日期（疾病/症状名称n）
# Query: 合并用药中用药原因是既往病史，合并用药开始日期早于对应既往病史的开始日期，请核实
df_primary = df_explode_aenos(cm[[SUBJID,FORMNM,RECID,'药物名称','开始日期','用药原因','相关既往病史详述']], '相关既往病史详述', 'MHNO')
df_related = mh[[SUBJID,RECID,'疾病/症状名称','确诊/开始日期']]
df_out_CM_SAS_04 = pd.merge(df_primary, df_related, how='left', left_on=[SUBJID,'MHNO'], right_on=[SUBJID,RECID])
df_out_CM_SAS_04 = df_out_CM_SAS_04[(df_out_CM_SAS_04['用药原因']=='既往病史')
                                    &(DateInterval(df_out_CM_SAS_04['开始日期'], df_out_CM_SAS_04['确诊/开始日期'])<0)]
df_out_CM_SAS_04['质疑文本'] = '合并用药中用药原因是既往病史，合并用药开始日期早于对应既往病史的开始日期，请核实'
df_out_CM_SAS_04.drop(columns=['MHNO'], inplace=True)

# %%

# MH_SAS_02
# DATA POINT: [筛选期]-[既往/现病史]-[既往病史序号] [筛选期]-[既往/现病史]-[疾病/症状名称] [共同页]-[合并用药]-[相关既往病史详述]
# Description: 相关既往病史详述=n and 无疾病/症状名称=n的既往病史
# Query: 合并用药中相关既往病史详述选择n，但未见序号为n的既往病史记录,请核实。
df_primary = df_explode_aenos(cm[[SUBJID,FORMNM,RECID,'相关既往病史详述']], '相关既往病史详述', 'MHNO')
df_related = mh[[SUBJID,RECID,'疾病/症状名称']]
df_out_MH_SAS_02 = pd.merge(df_primary, df_related, how='left', left_on=[SUBJID,'MHNO'], right_on=[SUBJID,RECID])
df_out_MH_SAS_02['质疑文本'] = df_out_MH_SAS_02.apply(lambda x: f'合并用药中相关既往病史详述选择{x["MHNO"]}，但未见序号为{x["MHNO"]}的既往病史记录,请核实。', axis=1)
df_out_MH_SAS_02 = df_out_MH_SAS_02[(df_out_MH_SAS_02['MHNO'].notna())&(df_out_MH_SAS_02['疾病/症状名称'].isna())]
df_out_MH_SAS_02.drop(columns=['MHNO'], inplace=True)

# ============================================================================
# 时序一致性核查
# ============================================================================
# (时序核查已在关联完整性核查中包含)

# ============================================================================
# 治疗结束页类
# ============================================================================

# EOTA_SAS_01
# DATA POINT: [共同页]-[不良事件]-[对卡瑞利珠单抗采取措施] [共同页]-[卡瑞利珠单抗治疗结束页]-[治疗结束日期/治疗结束主要原因/治疗结束主要原因详述]
# Description: 对卡瑞利珠单抗采取措施=永久停药 and 卡瑞利珠单抗治疗结束页应填写
# Query: 卡瑞利珠单抗治疗结束页缺失，请确认
aeacn = '对卡瑞利珠单抗采取措施'
df_primary = ae[[SUBJID,FORMNM,RECID,'不良事件名称',aeacn]]
df_related = eotex1[[SUBJID,'治疗结束日期','治疗结束主要原因','治疗结束主要原因详述']]
df_out_EOTA_SAS_01 = pd.merge(df_primary, df_related, how='left', on=[SUBJID])
df_out_EOTA_SAS_01 = df_out_EOTA_SAS_01[(df_out_EOTA_SAS_01[aeacn]=='永久停药')
                                        &(df_out_EOTA_SAS_01['治疗结束日期'].isna())]
df_out_EOTA_SAS_01['质疑文本'] = "卡瑞利珠单抗治疗结束页缺失，请确认"

# %%

# EOTB_SAS_01
# DATA POINT: [共同页]-[不良事件]-[对利妥昔单抗采取措施] [共同页]-[利妥昔单抗治疗结束页]-[治疗结束日期/治疗结束主要原因/治疗结束主要原因详述]
# Description: 对利妥昔单抗采取措施=永久停药 and 利妥昔单抗治疗结束页应填写
# Query: 利妥昔单抗治疗结束页缺失，请确认
aeacn = '对利妥昔单抗采取措施'
df_primary = ae[[SUBJID,FORMNM,RECID,'不良事件名称',aeacn]]
df_related = eotex2[[SUBJID,'治疗结束日期','治疗结束主要原因','治疗结束主要原因详述']]
df_out_EOTB_SAS_01 = pd.merge(df_primary, df_related, how='left', on=[SUBJID])
df_out_EOTB_SAS_01 = df_out_EOTB_SAS_01[(df_out_EOTB_SAS_01[aeacn]=='永久停药')
                                        &(df_out_EOTB_SAS_01['治疗结束日期'].isna())]
df_out_EOTB_SAS_01['质疑文本'] = "利妥昔单抗治疗结束页缺失，请确认"

# %%

# DS_SAS_01
# DATA POINT: [共同页]-[不良事件]-[AE的转归] [共同页]-[研究总结页]-[研究结束日期/研究结束原因/研究结束原因详述/最后获知受试者生存日期/撤回知情同意日期/死亡原因/其他死亡原因/死亡日期]
# Description: AE的转归=死亡 and 研究总结页应填写
# Query: 研究总结页缺失，请确认
df_primary = ae[[SUBJID,FORMNM,RECID,'不良事件名称','AE的转归']]
df_primary = df_primary[df_primary['AE的转归']=='死亡']
df_related = ds[[SUBJID,'研究结束日期','研究结束原因','研究结束原因详述']]
df_out_DS_SAS_01 = pd.merge(df_primary, df_related,how='left',on=SUBJID)
df_out_DS_SAS_01 = df_out_DS_SAS_01[df_out_DS_SAS_01['研究结束日期'].isnull()]
df_out_DS_SAS_01['质疑文本'] = '研究总结页缺失，请确认'

# %%

# DS_SAS_02
# DATA POINT: [生存随访]-[生存随访]-[受试者状态] [共同页]-[研究总结页]-[研究结束日期/研究结束原因/研究结束原因详述/最后获知受试者生存日期/撤回知情同意日期/死亡原因/其他死亡原因/死亡日期]
# Description: 受试者状态=死亡 and 研究总结页应填写
# Query: 研究总结页缺失，请确认
df_primary = fu[[SUBJID,'受试者状态']]
df_primary = df_primary[df_primary['受试者状态']=='死亡']
df_related = ds[[SUBJID,'研究结束日期','研究结束原因','研究结束原因详述']]
df_out_DS_SAS_02 = pd.merge(df_primary, df_related,how='left',on=SUBJID)
df_out_DS_SAS_02 = df_out_DS_SAS_02[df_out_DS_SAS_02['研究结束日期'].isnull()]
df_out_DS_SAS_02['质疑文本'] = '研究总结页缺失，请确认'

# %%

# DS_SAS_03
# DATA POINT: [共同页]-[研究总结页]-[研究结束日期] [ALL]-[ALL]-[ALL]
# Description: 所有日期均应早于等于研究结束日期
# Query: 所有日期均应早于等于研究结束日期，请确认
all_dates_df = collect_date_fields(forms_dict=raw_dfs)
df_related = ds[[SUBJID,'研究结束日期']]
df_out_DS_SAS_03 = pd.merge(all_dates_df, df_related,how='left',on=SUBJID)
df_out_DS_SAS_03 = df_out_DS_SAS_03[DateInterval(df_out_DS_SAS_03['DATE_FIELD'],df_out_DS_SAS_03['研究结束日期'])>0]
df_out_DS_SAS_03['质疑文本'] = '所有日期均应早于等于研究结束日期，请确认'

# %%

# DS_SAS_04
# DATA POINT: [共同页]-[研究总结页]-[死亡日期] [ALL]-[ALL]-[ALL]
# Description: 除研究结束日期&生存随访日期，所有日期均应早于等于死亡日期
# Query: 所有日期均应早于等于死亡日期，请确认
all_dates_df = collect_date_fields(forms_dict=raw_dfs)
all_dates_df = all_dates_df[~all_dates_df['DATE_FIELD'].isin(['研究结束日期','随访日期'])]
df_related = ds[[SUBJID,'死亡日期']]
df_out_DS_SAS_04 = pd.merge(all_dates_df, df_related,how='left',on=SUBJID)
df_out_DS_SAS_04 = df_out_DS_SAS_04[DateInterval(df_out_DS_SAS_04['DATE_FIELD'],df_out_DS_SAS_04['死亡日期'])>0]
df_out_DS_SAS_04['质疑文本'] = '所有日期均应早于等于死亡日期，请确认'

# ============================================================================
# 生存随访核查
# ============================================================================

# FU_SAS_01
# DATA POINT: [生存随访]-[生存随访]-[随访日期]
# Description: 首次生存随访后，每隔90±7天，应有一次生存随访。
# Query: 在生存随访（随访日期）后90±7天，应进行生存随访，请核实是否缺失。

# 1. 获取每位受试者的所有生存随访记录（按日期排序）
fu_sorted = fu[[SUBJID, '随访日期']].copy()
fu_sorted['随访日期'] = pd.to_datetime(fu_sorted['随访日期'], errors='coerce')
fu_sorted = fu_sorted.dropna(subset=['随访日期'])  # 去掉无效日期
fu_sorted = fu_sorted.sort_values([SUBJID, '随访日期'])

# 2. 定义核查参数
expected_interval_days = 90          # 标准间隔
window_before = 7                    # 允许提前7天
window_after  = 7                    # 允许延迟7天
tolerance_range = (expected_interval_days - window_before, expected_interval_days + window_after)  # 83~97天

# 核查截止日期：数据导出日期 + 宽限期（这里取数据文件时间 2026-02-10 + 7天）
cutoff_date = pd.to_datetime('2026-02-17')   # 宽限到2月17日

# 3. 用于存放缺失核查结果
missing_fu_records = []

# 逐位受试者检查
for subjid, group in fu_sorted.groupby(SUBJID):
    visits = group['随访日期'].tolist()
    if not visits:
        continue
    
    # 从第一次随访开始检查后续应有的随访
    for i in range(len(visits) - 1):
        last_visit = visits[i]
        next_actual = visits[i + 1]
        
        # 计算理论上应该进行的下一次随访时间窗口
        expected_start = last_visit + pd.Timedelta(days=tolerance_range[0])   # 最早83天后
        expected_end   = last_visit + pd.Timedelta(days=tolerance_range[1])   # 最晚97天后
        
        # 如果实际的下一次随访落在窗口外（太晚），说明中间可能缺失
        if next_actual > expected_end:
            # 在上一次随访后的预期窗口内没有记录 → 缺失
            missing_fu_records.append({
                SUBJID: subjid,
                '上次随访日期': last_visit.strftime('%Y-%m-%d'),
                '预期下次随访日期范围': f"{expected_start.strftime('%Y-%m-%d')} ~ {expected_end.strftime('%Y-%m-%d')}",
                '实际下次随访日期': next_actual.strftime('%Y-%m-%d'),
                '质疑文本': f'生存随访缺失：上次随访日期为{last_visit.strftime("%Y-%m-%d")}，应在90±7天内（{expected_start.strftime("%Y-%m-%d")} ~ {expected_end.strftime("%Y-%m-%d")}）进行下次随访，但实际下次随访日期为{next_actual.strftime("%Y-%m-%d")}，请核实是否缺失随访记录。'
            })
    
    # 检查最后一次随访后是否还应有未完成的随访（截至 cutoff_date）
    last_visit = visits[-1]
    expected_next_start = last_visit + pd.Timedelta(days=tolerance_range[0])
    expected_next_end   = last_visit + pd.Timedelta(days=tolerance_range[1])
    
    # 如果预期的最早随访时间已到，但当前日期仍未超出宽限截止日，则认为应有而未有
    if expected_next_start <= cutoff_date and expected_next_end >= pd.to_datetime('2026-02-10'):
        missing_fu_records.append({
            SUBJID: subjid,
            '上次随访日期': last_visit.strftime('%Y-%m-%d'),
            '预期下次随访日期范围': f"{expected_next_start.strftime('%Y-%m-%d')} ~ {expected_next_end.strftime('%Y-%m-%d')}",
            '实际下次随访日期': None,
            '质疑文本': f'生存随访缺失：上次随访日期为{last_visit.strftime("%Y-%m-%d")}，应在90±7天内（{expected_next_start.strftime("%Y-%m-%d")} ~ {expected_next_end.strftime("%Y-%m-%d")}）进行下次随访，但截至目前未见记录，请核实。'
        })

# 4. 转为DataFrame
if missing_fu_records:
    df_out_FU_SAS_01 = pd.DataFrame(missing_fu_records)
else:
    # 如果没有缺失，创建一个空表结构（便于后续统一合并输出）
    df_out_FU_SAS_01 = pd.DataFrame(columns=[SUBJID, '上次随访日期', '预期下次随访日期范围', '实际下次随访日期', '质疑文本'])

# %%
"""程序尾：生成汇总TOTAL页及输出Excel文件"""
# 定义所有核查项及其描述（用于生成TOTAL页统计）
check_items = [
    ('AE_SAS_01', '重复的不良事件记录，请核实。'),
    ('AE_SAS_02', '不良事件记录与既往病史重复，请核实。'),
    ('AE_SAS_03', '不良事件"是否有合并用药治疗"选择"是"，但合并用药中未见对应AE序号记录，请核实。'),
    
    ('CM_SAS_01', '重复的合并用药记录，请核实。'),
    ('CM_SAS_02', '合并用药中相关AE序号选择n，但对应不良事件"是否有合并用药治疗"选择"否"，请核实。'),
    ('CM_SAS_03', '合并用药用药原因是AE，但合并用药开始日期早于对应AE开始日期，请核实。'),
    ('CM_SAS_04', '合并用药用药原因是既往病史，但合并用药开始日期早于对应既往病史开始日期，请核实。'),
    
    ('MH_SAS_01', '重复的既往病史记录，请核实。'),
    ('MH_SAS_02', '合并用药中相关既往病史详述选择n，但未见对应序号的既往病史记录，请核实。'),
    
    ('ECG_SAS_01', '重复的ECG检查记录，请核实。'),
    ('ECHO_SAS_01', '重复的ECHO检查记录，请核实。'),
    ('ECOG_SAS_01', '重复的ECOG评分记录，请核实。'),
    ('HBV_SAS_01', '重复的HBV检查记录，请核实。'),
    ('HCV_SAS_01', '重复的HCV检查记录，请核实。'),
    ('HCG_SAS_01', '重复的HCG检查记录，请核实。'),
    
    ('LBA_SAS_01', '重复的血常规检查记录，请核实。'),
    ('LBB_SAS_01', '重复的血生化检查记录，请核实。'),
    ('LBC_SAS_01', '重复的尿常规检查记录，请核实。'),
    ('LBD_SAS_01', '重复的24h尿蛋白定量检查记录，请核实。'),
    ('LBE_SAS_01', '重复的大便常规检查记录，请核实。'),
    ('LBF_SAS_01', '重复的血脂肪酶检查记录，请核实。'),
    ('LBG_SAS_01', '重复的凝血功能检查记录，请核实。'),
    ('LBH_SAS_01', '重复的甲状腺功能检查记录，请核实。'),
    ('LBJ_SAS_01', '重复的心肌酶谱检查记录，请核实。'),
    ('LBK_SAS_01', '重复的血淀粉酶检查记录，请核实。'),
    ('LBL_SAS_01', '重复的血沉检查记录，请核实。'),
    ('LBM_SAS_01', '重复的β2微球蛋白检查记录，请核实。'),
    
    ('PE_SAS_01', '重复的体格检查记录，请核实。'),
    ('VS_SAS_01', '重复的生命体征检查记录，请核实。'),
    ('WT_SAS_01', '重复的体重检查记录，请核实。'),
    ('XH_SAS_01', '重复的病毒学定性检查记录，请核实。'),
    
    ('EOTA_SAS_01', '对卡瑞利珠单抗永久停药，但卡瑞利珠单抗治疗结束页缺失，请确认。'),
    ('EOTB_SAS_01', '对利妥昔单抗永久停药，但利妥昔单抗治疗结束页缺失，请确认。'),
    
    ('DS_SAS_01', 'AE转归为死亡，但研究总结页缺失，请确认。'),
    ('DS_SAS_02', '受试者状态为死亡，但研究总结页缺失，请确认。'),
    ('DS_SAS_03', '日期字段晚于研究结束日期，请确认。'),
    ('DS_SAS_04', '日期字段（除研究结束日期及生存随访日期外）晚于死亡日期，请确认。'),
    
    ('FU_SAS_01', '生存随访缺失：上次随访后90±7天内未见下次随访记录，请核实。'),
]

# 自动统计行数（变量不存在或为空时记为0）
rows = []
for code, desc in check_items:
    var_name = f"df_out_{code}"
    count = len(globals().get(var_name, pd.DataFrame())) if var_name in globals() else 0
    rows.append(count)

# 构建 total DataFrame
total_data = {
    "核查编号": [code for code, _ in check_items],
    "行数": rows,
    "描述": [desc for _, desc in check_items]
}

total = pd.DataFrame(total_data)
total['核查编号'] = total['核查编号'].apply(
    lambda x: f'=HYPERLINK("#\'{x}\'!A1", "{x}")'
)
# 按行数降序排序（方便快速看到问题最多的核查）
total = total.sort_values(by="行数", ascending=False).reset_index(drop=True)

filepath = f'output/{PROJECT_NAME}_数据清理报告_{today}.xlsx'


dfs = {
    'TOTAL': total,
    
    # 重复记录核查
    'AE_SAS_01': df_out_AE_SAS_01,
    'CM_SAS_01': df_out_CM_SAS_01,
    'ECG_SAS_01': df_out_ECG_SAS_01,
    'ECHO_SAS_01': df_out_ECHO_SAS_01,
    'ECOG_SAS_01': df_out_ECOG_SAS_01,
    'HBV_SAS_01': df_out_HBV_SAS_01,
    'HCV_SAS_01': df_out_HCV_SAS_01,
    'HCG_SAS_01': df_out_HCG_SAS_01,
    'LBA_SAS_01': df_out_LBA_SAS_01,
    'LBB_SAS_01': df_out_LBB_SAS_01,
    'LBC_SAS_01': df_out_LBC_SAS_01,
    'LBD_SAS_01': df_out_LBD_SAS_01,
    'LBE_SAS_01': df_out_LBE_SAS_01,
    'LBF_SAS_01': df_out_LBF_SAS_01,
    'LBG_SAS_01': df_out_LBG_SAS_01,
    'LBH_SAS_01': df_out_LBH_SAS_01,
    'LBJ_SAS_01': df_out_LBJ_SAS_01,
    'LBK_SAS_01': df_out_LBK_SAS_01,
    'LBL_SAS_01': df_out_LBL_SAS_01,
    'LBM_SAS_01': df_out_LBM_SAS_01,
    'MH_SAS_01': df_out_MH_SAS_01,
    'PE_SAS_01': df_out_PE_SAS_01,
    'VS_SAS_01': df_out_VS_SAS_01,
    'WT_SAS_01': df_out_WT_SAS_01,
    'XH_SAS_01': df_out_XH_SAS_01,
    
    # 跨表单一致性核查
    'AE_SAS_02': df_out_AE_SAS_02,
    
    # 关联完整性核查（正向 + 反向）
    'AE_SAS_03': df_out_AE_SAS_03,
    'CM_SAS_02': df_out_CM_SAS_02,
    'CM_SAS_03': df_out_CM_SAS_03,
    'CM_SAS_04': df_out_CM_SAS_04,
    'MH_SAS_02': df_out_MH_SAS_02,
    
    # 治疗结束页核查
    'EOTA_SAS_01': df_out_EOTA_SAS_01,
    'EOTB_SAS_01': df_out_EOTB_SAS_01,
    
    # 研究时间与状态核查
    'DS_SAS_01': df_out_DS_SAS_01,
    'DS_SAS_02': df_out_DS_SAS_02,
    'DS_SAS_03': df_out_DS_SAS_03,
    'DS_SAS_04': df_out_DS_SAS_04,
    
    # 生存随访核查
    'FU_SAS_01': df_out_FU_SAS_01,
}

write_excel(filepath, dfs, isCompeleted=False)

print(f"\n程序执行完成！")
print(f"输出文件: {filepath}")
print(f"共生成 {len(check_items)} 个核查项")
print(f"报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
