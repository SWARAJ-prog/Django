from django import forms
from .models import Student

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['name', 'email', 'enrolled_courses']
        widgets = {
            'enrolled_courses': forms.CheckboxSelectMultiple
        }

