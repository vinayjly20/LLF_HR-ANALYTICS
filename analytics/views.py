from django.shortcuts import render, redirect
from django.http import JsonResponse
from .data_service import get_all_dashboard_data, reload_data
from .auth_service import authenticate, get_all_users, add_user, delete_user, update_user
import json
import shutil
from pathlib import Path

DATA_PATH = Path(__file__).parent / 'data.xlsx'


def get_session_user(request):
    return request.session.get('user')


def login_required(fn):
    def wrapper(request, *args, **kwargs):
        if not get_session_user(request):
            return redirect('login')
        return fn(request, *args, **kwargs)
    wrapper.__name__ = fn.__name__
    return wrapper


def admin_required(fn):
    def wrapper(request, *args, **kwargs):
        user = get_session_user(request)
        if not user:
            return redirect('login')
        if user.get('role') != 'admin':
            return redirect('dashboard')
        return fn(request, *args, **kwargs)
    wrapper.__name__ = fn.__name__
    return wrapper


# ── Auth ──────────────────────────────────────────────────────────────────────

def login_view(request):
    if get_session_user(request):
        return redirect('dashboard')
    error = None
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()
        user = authenticate(username, password)
        if user:
            request.session['user'] = user
            return redirect('dashboard')
        error = 'Invalid username or password.'
    return render(request, 'analytics/login.html', {'error': error})


def logout_view(request):
    request.session.flush()
    return redirect('login')


# ── Dashboard ─────────────────────────────────────────────────────────────────

@login_required
def dashboard(request):
    project_name = request.GET.get('project_name', 'All')
    data = get_all_dashboard_data(
        project_name=project_name if project_name != 'All' else None,
    )
    template_columns = [
        'Ecode', 'Old Emp Code', 'Employee Name', 'DOB', 'Gender', 'Marital Status',
        'Email ID', 'Personal Email id', 'Mobile Number', 'Employee Status', 'First DOJ',
        'Hire Date', 'Start HC', 'Probation End date', 'Contract end Date', 'Work Location',
        'Centre/Office/On-site/WFH', 'State', 'Region', 'HOD', "Manager's Ecode",
        'Reporting Manager_Name', 'TM/RM', 'Vertical', 'Sub Vertical', 'Designation',
        'Role', 'Employee Grade', 'Employment Status', 'Project Name', 'Project Location',
        'Trade', 'Exits', 'Actual LWD', 'Reason for Separation', 'Vol/Invol',
        'Rehire - Yes/No', 'Influence', 'People - HoD', 'Salary Slab',
        'Tenure (Months)', 'Tenure Ending'
    ]
    context = {
        'kpis': data['kpis'],
        'chart_data': json.dumps(data),
        'filter_options': data['filter_options'],
        'active_filters': data['active_filters'],
        'user': get_session_user(request),
        'template_columns': template_columns,
        'template_columns_json': json.dumps(template_columns),
    }
    return render(request, 'analytics/dashboard.html', context)


@login_required
def api_data(request):
    project_name = request.GET.get('project_name', None)
    data = get_all_dashboard_data(project_name=project_name)
    return JsonResponse(data)


# ── Admin Panel ───────────────────────────────────────────────────────────────

@admin_required
def admin_panel(request):
    users = get_all_users()
    msg = request.session.pop('admin_msg', None)
    msg_type = request.session.pop('admin_msg_type', 'success')
    return render(request, 'analytics/admin.html', {
        'users': users,
        'user': get_session_user(request),
        'msg': msg,
        'msg_type': msg_type,
    })


@admin_required
def user_add(request):
    if request.method == 'POST':
        ok, msg = add_user(
            request.POST.get('username','').strip(),
            request.POST.get('password','').strip(),
            request.POST.get('role','user'),
            request.POST.get('full_name','').strip(),
            request.POST.get('email','').strip(),
        )
        request.session['admin_msg'] = msg
        request.session['admin_msg_type'] = 'success' if ok else 'error'
    return redirect('admin_panel')


@admin_required
def user_delete(request, username):
    current = get_session_user(request)
    if username == current['username']:
        request.session['admin_msg'] = "You cannot delete your own account."
        request.session['admin_msg_type'] = 'error'
    else:
        ok, msg = delete_user(username)
        request.session['admin_msg'] = msg
        request.session['admin_msg_type'] = 'success' if ok else 'error'
    return redirect('admin_panel')


@admin_required
def user_edit(request, username):
    if request.method == 'POST':
        data = {k: v.strip() for k, v in {
            'password':  request.POST.get('password',''),
            'role':      request.POST.get('role',''),
            'full_name': request.POST.get('full_name',''),
            'email':     request.POST.get('email',''),
        }.items() if v.strip()}
        ok, msg = update_user(username, data)
        request.session['admin_msg'] = msg
        request.session['admin_msg_type'] = 'success' if ok else 'error'
    return redirect('admin_panel')


@admin_required
def upload_data(request):
    if request.method == 'POST' and request.FILES.get('data_file'):
        f = request.FILES['data_file']
        if not f.name.endswith('.xlsx'):
            request.session['admin_msg'] = 'Only .xlsx files are accepted.'
            request.session['admin_msg_type'] = 'error'
        else:
            if DATA_PATH.exists():
                shutil.copy(DATA_PATH, DATA_PATH.with_suffix('.xlsx.bak'))
            with open(DATA_PATH, 'wb') as dest:
                for chunk in f.chunks():
                    dest.write(chunk)
            reload_data()
            request.session['admin_msg'] = f'Data updated successfully from "{f.name}".'
            request.session['admin_msg_type'] = 'success'
    return redirect('admin_panel')


@admin_required
def bulk_upload_users(request):
    if request.method == 'POST' and request.FILES.get('csv_file'):
        import csv
        import io
        f = request.FILES['csv_file']
        if not f.name.endswith('.csv'):
            request.session['admin_msg'] = 'Only .csv files are accepted.'
            request.session['admin_msg_type'] = 'error'
            return redirect('admin_panel')

        text = f.read().decode('utf-8-sig')
        reader = csv.DictReader(io.StringIO(text))
        created, skipped, errors = 0, 0, []

        for i, row in enumerate(reader, start=2):
            username  = (row.get('username') or '').strip()
            password  = (row.get('password') or '').strip()
            role      = (row.get('role') or 'user').strip().lower()
            full_name = (row.get('full_name') or '').strip()
            email     = (row.get('email') or '').strip()

            if not username or not password:
                errors.append(f'Row {i}: missing username or password')
                continue
            if role not in ('admin', 'user'):
                errors.append(f'Row {i} ({username}): invalid role "{role}"')
                continue

            ok, msg = add_user(username, password, role, full_name, email)
            if ok:
                created += 1
            else:
                skipped += 1

        parts = [f'{created} user(s) created']
        if skipped:  parts.append(f'{skipped} skipped (already exist)')
        if errors:   parts.append(f'{len(errors)} error(s): ' + '; '.join(errors[:3]))
        request.session['admin_msg'] = ' · '.join(parts)
        request.session['admin_msg_type'] = 'success' if created > 0 else 'error'
    return redirect('admin_panel')
