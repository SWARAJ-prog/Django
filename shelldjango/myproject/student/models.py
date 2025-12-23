from django.db import models

class Student(models.Model):
    name = models.CharField(max_length=100)
    roll_no = models.IntegerField()
    course = models.CharField(max_length=100)
    marks = models.FloatField()

    def __str__(self):
        return self.name
