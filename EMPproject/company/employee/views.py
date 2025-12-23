# EMPproject/company/employee/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Count, Avg, Q
from django.db import IntegrityError
from django.http import HttpResponse
from django.contrib import messages
from .models import Employee
from .forms import EmployeeForm

import csv
import io
import traceback


def view_employee(request):
    """
    List view with optional search, department filter, and pagination.
    """
    search = request.GET.get('search', '').strip()
    department = request.GET.get('department', '').strip()

    employees = Employee.objects.all().order_by('-id')

    if search:
        employees = employees.filter(
            Q(name__icontains=search) |
            Q(EmpEmail__icontains=search) |
            Q(EmpPhone__icontains=search)
        )

    if department:
        employees = employees.filter(department__iexact=department)

    paginator = Paginator(employees, 8)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    departments = Employee.objects.values_list('department', flat=True).distinct()
    avg_salary = Employee.objects.aggregate(Avg('salary'))['salary__avg'] or 0
    recent = Employee.objects.order_by('-id')[:5]

    # Department-wise employee count for chart
    dept_counts = (
        Employee.objects.values('department')
        .annotate(count=Count('id'))
        .order_by('-count')
    )
    chart_labels = [d['department'] for d in dept_counts]
    chart_data = [d['count'] for d in dept_counts]

    return render(request, 'employee/view_employee.html', {
        'employees': page_obj,       # ✅ Matches template variable
        'departments': departments,
        'avg_salary': avg_salary,
        'recent': recent,
        'chart_labels': chart_labels,
        'chart_data': chart_data,
    })



def add_employee(request):
    if request.method == "POST":
        EmpID = request.POST.get('EmpID')
        name = request.POST.get('name')
        EmpEmail = request.POST.get('EmpEmail')
        EmpPhone = request.POST.get('EmpPhone')
        EmpAddress = request.POST.get('EmpAddress')
        designation = request.POST.get('designation')
        department = request.POST.get('department')
        salary = request.POST.get('salary')

        # Validation: all fields must be filled
        if not all([EmpID, name, EmpEmail, EmpPhone, EmpAddress, designation, department, salary]):
            messages.error(request, "⚠️ Please fill all fields!")
            return render(request, 'employee/add_employee.html')

        # Prevent duplicates
        if Employee.objects.filter(EmpID=EmpID).exists():
            messages.error(request, f"⚠️ Employee ID {EmpID} already exists.")
            return render(request, 'employee/add_employee.html')

        # Save to database
        Employee.objects.create(
            EmpID=EmpID,
            name=name,
            EmpEmail=EmpEmail,
            EmpPhone=EmpPhone,
            EmpAddress=EmpAddress,
            designation=designation,
            department=department,
            salary=salary
        )

        messages.success(request, f"✅ Employee '{name}' added successfully!")
        return redirect('view_employee')  # <—— this is the key line

    return render(request, 'employee/add_employee.html')


def edit_employee(request, id):
    emp = get_object_or_404(Employee, id=id)

    if request.method == 'POST':
        emp.name = request.POST.get('name')
        emp.EmpEmail = request.POST.get('EmpEmail')
        emp.EmpPhone = request.POST.get('EmpPhone')
        emp.department = request.POST.get('department')
        emp.salary = request.POST.get('salary')
        emp.EmpAddress = request.POST.get('EmpAddress', emp.EmpAddress)
        emp.designation = request.POST.get('designation', emp.designation)

        emp.save()
        messages.success(request, "✅ Employee updated successfully!")
        return redirect('view_employee')

    return render(request, 'employee/edit_employee.html', {'employee': emp})


def delete_employee(request, id):
    emp = get_object_or_404(Employee, id=id)
    emp.delete()
    messages.success(request, "🗑️ Employee deleted successfully!")
    return redirect('view_employee')


def dashboard(request):
    total_employees = Employee.objects.count()
    avg_salary = Employee.objects.aggregate(avg=Avg('salary'))['avg'] or 0
    by_designation = Employee.objects.values('designation').annotate(count=Count('id')).order_by('-count')
    return render(request, 'employee/dashboard.html', {
        'total_employees': total_employees,
        'avg_salary': round(avg_salary, 2),
        'by_designation': by_designation,
    })


def export_csv(request):
    qs = Employee.objects.all().order_by('EmpID')
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="employees_export.csv"'
    writer = csv.writer(response)
    writer.writerow(['EmpID', 'Name', 'Designation', 'Department', 'Salary', 'Email', 'Phone', 'Address'])
    for e in qs:
        writer.writerow([e.EmpID, e.name, e.designation, e.department, e.salary, e.EmpEmail, e.EmpPhone, e.EmpAddress])
    return response


def import_csv(request):
    preview_html = None
    if request.method == 'POST' and request.FILES.get('csv_file'):
        csv_file = request.FILES['csv_file']
        try:
            data = csv_file.read().decode('utf-8')
        except Exception:
            data = csv_file.read().decode('latin-1')

        reader = csv.DictReader(io.StringIO(data))
        rows = []
        for i, r in enumerate(reader):
            rows.append(r)
            if i >= 9:
                break

        if request.POST.get('confirm_import'):
            created = 0
            errors = 0
            reader2 = csv.DictReader(io.StringIO(data))
            for row in reader2:
                try:
                    empid_raw = row.get('EmpID') or ''
                    empid = empid_raw.strip() if empid_raw.strip() else None
                    name = row.get('name') or row.get('Name') or ''
                    designation = row.get('designation') or ''
                    department = row.get('department') or ''
                    salary_raw = row.get('salary') or '0'
                    salary = float(salary_raw) if salary_raw else 0.0
                    email = row.get('email') or ''
                    phone = row.get('phone') or ''
                    address = row.get('address') or ''

                    if empid and Employee.objects.filter(EmpID=empid).exists():
                        errors += 1
                        continue

                    Employee.objects.create(
                        EmpID=empid,
                        name=name,
                        designation=designation,
                        department=department,
                        salary=salary,
                        EmpEmail=email,
                        EmpPhone=phone,
                        EmpAddress=address
                    )
                    created += 1
                except Exception:
                    errors += 1
                    continue

            messages.success(request, f'✅ Imported {created} rows. {errors} rows skipped/failed.')
            return redirect('view_employee')

        preview_html = rows

    return render(request, 'employee/import_csv.html', {'preview': preview_html})
