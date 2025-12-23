from django.db import models

class Employee(models.Model):
    EmpID = models.CharField(max_length=20, unique=False)
    name = models.CharField(max_length=100)
    EmpEmail = models.EmailField(unique=False)
    EmpPhone = models.CharField(max_length=15)
    EmpAddress = models.TextField()
    designation = models.CharField(max_length=50)
    department = models.CharField(max_length=50)
    date_joined = models.DateField(auto_now_add=True)
    salary = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.name})"
