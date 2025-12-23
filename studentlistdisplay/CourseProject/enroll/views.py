from django.shortcuts import render, redirect
from .models import Course, Student
from .forms import StudentForm

def home(request):
    courses = Course.objects.all()
    return render(request, 'home.html', {'courses': courses})

def enroll_student(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('student_list')
    else:
        form = StudentForm()
    return render(request, 'enroll.html', {'form': form})

def student_list(request):
    students = Student.objects.all()
    return render(request, 'students.html', {'students': students})
