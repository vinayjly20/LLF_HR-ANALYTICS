import pandas as pd
import numpy as np
from pathlib import Path

DATA_PATH = Path(__file__).parent / 'data.xlsx'
_cache = {}


def reload_data():
    _cache.clear()


def load_data():
    if 'df' in _cache:
        return _cache['df'].copy()
    df = pd.read_excel(DATA_PATH)
    # Strip surrounding quotes AND spaces from column names (Excel quirk)
    df.columns = df.columns.str.strip().str.strip("'").str.strip('"').str.strip()
    # Strip whitespace from string value columns
    for col in ['Employee Status', 'Gender', 'Vertical', 'Project Name',
                'Exits', 'Vol/Invol', 'Salary Slab', 'Designation', 'Role',
                'Reason for Separation', 'Marital Status', 'Region',
                'Employment Status']:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
            df[col] = df[col].replace({'nan': None, 'None': None, '': None})
    _cache['df'] = df
    return df.copy()


def apply_filters(df, project_name=None):
    if project_name and project_name != 'All':
        df = df[df['Project Name'] == project_name]
    return df


def get_filter_options():
    df = load_data()
    projects = sorted(df['Project Name'].dropna().unique().tolist())
    return {
        'project_names': ['All'] + projects,
    }


def get_summary_kpis(df):
    total = len(df)
    active = int((df['Employee Status'] == 'Active').sum())
    inactive = int((df['Employee Status'] == 'Inactive').sum())
    attrition_rate = round((inactive / total) * 100, 1) if total > 0 else 0
    avg_tenure = round(float(df['Tenure (Months)'].mean()), 1) if df['Tenure (Months)'].notna().any() else 0
    male = int((df['Gender'] == 'Male').sum())
    female = int((df['Gender'] == 'Female').sum())
    return {
        'total_employees': total,
        'active': active,
        'inactive': inactive,
        'attrition_rate': attrition_rate,
        'avg_tenure': avg_tenure,
        'male_count': male,
        'female_count': female,
    }


def get_gender_distribution(df):
    counts = df['Gender'].value_counts()
    return {'labels': counts.index.tolist(), 'values': [int(v) for v in counts.values]}


def get_vertical_headcount(df):
    counts = df['Vertical'].value_counts().head(10)
    return {'labels': counts.index.tolist(), 'values': [int(v) for v in counts.values]}


def get_region_distribution(df):
    counts = df['Region'].value_counts()
    return {'labels': counts.index.tolist(), 'values': [int(v) for v in counts.values]}


def get_attrition_reasons(df):
    exited = df[df['Exits'].notna()]
    counts = exited['Reason for Separation'].value_counts()
    return {'labels': counts.index.tolist(), 'values': [int(v) for v in counts.values]}


def get_vol_invol(df):
    exited = df[df['Vol/Invol'].notna()]
    counts = exited['Vol/Invol'].value_counts()
    return {'labels': counts.index.tolist(), 'values': [int(v) for v in counts.values]}


def get_salary_slab(df):
    slab_order = ['0 -18 K', '>18 K - <20 K', '>20K - <30K', '>30K - <75K', '>75K <1L', '>1L to 2 L', '>2L']
    counts  = df['Salary Slab'].value_counts()
    exited  = df[df['Exits'].notna()]['Salary Slab'].value_counts()
    labels, values, attrition, attrition_rate = [], [], [], []
    for s in slab_order:
        if s in counts:
            total_s   = int(counts[s])
            exited_s  = int(exited.get(s, 0))
            rate      = round((exited_s / total_s) * 100, 1) if total_s > 0 else 0
            labels.append(s)
            values.append(total_s)
            attrition.append(exited_s)
            attrition_rate.append(rate)
    return {
        'labels':         labels,
        'values':         values,
        'attrition':      attrition,
        'attrition_rate': attrition_rate,
    }


def get_employment_type(df):
    counts = df['Employment Status'].value_counts()
    return {'labels': counts.index.tolist(), 'values': [int(v) for v in counts.values]}


def get_designation_distribution(df):
    counts = df['Designation'].value_counts().head(8)
    return {'labels': counts.index.tolist(), 'values': [int(v) for v in counts.values]}


def get_location_headcount(df):
    counts = df['Work Location'].value_counts().head(12)
    return {'labels': counts.index.tolist(), 'values': [int(v) for v in counts.values]}


def get_active_vs_inactive_by_vertical(df):
    top_verticals = df['Vertical'].value_counts().head(6).index.tolist()
    filtered = df[df['Vertical'].isin(top_verticals)]
    if filtered.empty:
        return {'labels': [], 'active': [], 'inactive': []}
    grouped = filtered.groupby(['Vertical', 'Employee Status']).size().unstack(fill_value=0)
    return {
        'labels': grouped.index.tolist(),
        'active': [int(v) for v in grouped.get('Active', pd.Series(0, index=grouped.index))],
        'inactive': [int(v) for v in grouped.get('Inactive', pd.Series(0, index=grouped.index))],
    }


def get_marital_status(df):
    counts = df[df['Marital Status'] != '--']['Marital Status'].value_counts()
    return {'labels': counts.index.tolist(), 'values': [int(v) for v in counts.values]}



def get_monthly_exit_trend(df):
    exited = df[df['Exits'].notna()].copy()
    if exited.empty:
        return {'labels': [], 'fy_numbers': [], 'total': [], 'voluntary': [], 'involuntary': []}
    exited['LWD'] = pd.to_datetime(exited['Actual LWD'], errors='coerce')
    exited = exited.dropna(subset=['LWD'])
    fy_order  = {4:1,5:2,6:3,7:4,8:5,9:6,10:7,11:8,12:9,1:10,2:11,3:12}
    fy_names  = {4:'April',5:'May',6:'June',7:'July',8:'August',9:'September',
                 10:'October',11:'November',12:'December',1:'January',2:'February',3:'March'}
    exited['FY_Num']  = exited['LWD'].dt.month.map(fy_order)
    exited['FY_Name'] = exited['LWD'].dt.month.map(fy_names)
    grouped = exited.groupby(['FY_Num','FY_Name']).agg(
        Total      =('Exits',    'count'),
        Voluntary  =('Vol/Invol', lambda x: (x=='Voluntary').sum()),
        Involuntary=('Vol/Invol', lambda x: (x=='Involuntary').sum())
    ).reset_index().sort_values('FY_Num')
    return {
        'labels':      grouped['FY_Name'].tolist(),
        'fy_numbers':  [int(v) for v in grouped['FY_Num']],
        'total':       [int(v) for v in grouped['Total']],
        'voluntary':   [int(v) for v in grouped['Voluntary']],
        'involuntary': [int(v) for v in grouped['Involuntary']],
    }


def get_designation_attrition_analysis(df):
    top = df['Designation'].value_counts().head(10).index.tolist()
    sub = df[df['Designation'].isin(top)].copy()
    grouped = sub.groupby('Designation').agg(
        Total   =('Ecode',           'count'),
        Active  =('Employee Status', lambda x: (x == 'Active').sum()),
        Attrition=('Exits',          lambda x: x.notna().sum()),
    ).reset_index()
    grouped = grouped.sort_values('Total', ascending=True)   # ascending for horizontal bar
    total_list     = [int(v) for v in grouped['Total']]
    attrition_list = [int(v) for v in grouped['Attrition']]
    rate_list      = [round(a/t*100, 1) if t else 0 for a, t in zip(attrition_list, total_list)]
    return {
        'labels':    grouped['Designation'].tolist(),
        'total':     total_list,
        'active':    [int(v) for v in grouped['Active']],
        'attrition': attrition_list,
        'rate':      rate_list,
    }


def get_exit_by_tenure(df):
    exited = df[df['Exits'].notna()].copy()
    exited['Tenure (Months)'] = pd.to_numeric(exited['Tenure (Months)'], errors='coerce')
    exited = exited.dropna(subset=['Tenure (Months)'])

    bins   = [0, 3, 6, 12, 18, 24, float('inf')]
    labels = ['0-3 Months', '3-6 Months', '6-12 Months', '12-18 Months', '18-24 Months', '24+ Months']
    exited['tenure_band'] = pd.cut(exited['Tenure (Months)'], bins=bins, labels=labels, right=True)

    # Count per band
    counts = exited['tenure_band'].value_counts().reindex(labels, fill_value=0)

    # Vol / Invol split per band
    vol_counts   = exited[exited['Vol/Invol'] == 'Voluntary']['tenure_band'].value_counts().reindex(labels, fill_value=0)
    invol_counts = exited[exited['Vol/Invol'] == 'Involuntary']['tenure_band'].value_counts().reindex(labels, fill_value=0)

    # Avg tenure per band (for tooltip)
    avg_tenure = exited.groupby('tenure_band', observed=True)['Tenure (Months)'].mean().reindex(labels)
    avg_tenure = [round(float(v), 1) if pd.notna(v) else 0 for v in avg_tenure]

    total_exits = len(exited)
    pct = [round(int(counts[l]) / total_exits * 100, 1) if total_exits else 0 for l in labels]

    return {
        'labels':      labels,
        'total':       [int(counts[l])      for l in labels],
        'voluntary':   [int(vol_counts[l])   for l in labels],
        'involuntary': [int(invol_counts[l]) for l in labels],
        'avg_tenure':  avg_tenure,
        'pct':         pct,
    }

def get_all_dashboard_data(project_name=None):
    df = load_data()
    df = apply_filters(df, project_name=project_name)
    return {
        'kpis': get_summary_kpis(df),
        'gender': get_gender_distribution(df),
        'vertical': get_vertical_headcount(df),
        'region': get_region_distribution(df),
        'attrition_reasons': get_attrition_reasons(df),
        'vol_invol': get_vol_invol(df),
        'salary_slab': get_salary_slab(df),
        'employment_type': get_employment_type(df),
        'designation': get_designation_distribution(df),
        'location': get_location_headcount(df),
        'active_inactive_vertical': get_active_vs_inactive_by_vertical(df),
        'marital_status': get_marital_status(df),
        'monthly_exit_trend': get_monthly_exit_trend(df),
        'designation_attrition': get_designation_attrition_analysis(df),
        'exit_by_tenure': get_exit_by_tenure(df),
        'filter_options': get_filter_options(),
        'active_filters': {
            'project_name': project_name or 'All',
        }
    }
