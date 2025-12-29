from django.db import models
from django.contrib.auth.models import User
import json

class Teacher(models.Model):
    """Translates Teacher. java"""
    name = models.CharField(max_length=100)
    subject = models.CharField(max_length=100)
    assigned = models.IntegerField(default=0)
    
    def __str__(self):
        return f"{self.name} - {self.subject}"
    
    class Meta:
        db_table = 'teachers'


class StudentGroup(models.Model):
    """Translates StudentGroup.java"""
    name = models.CharField(max_length=100)
    subjects = models.JSONField()  # Store as ["subject1", "subject2"]
    hours = models.JSONField()     # Store as [5, 7, 3]
    
    def __str__(self):
        return self.name
    
    @property
    def nosubject(self):
        return len(self.subjects)
    
    class Meta:
        db_table = 'student_groups'


class TimetableGeneration(models.Model):
    """Store generated timetables"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    days_per_week = models.IntegerField(default=5)
    hours_per_day = models.IntegerField(default=6)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    fitness_score = models.FloatField(null=True, blank=True)
    result_data = models.JSONField(null=True, blank=True)  # Store the generated timetable
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'timetable_generations'
        ordering = ['-created_at']


class TimetableInput(models.Model):
    """Store input configuration"""
    generation = models.ForeignKey(TimetableGeneration, on_delete=models.CASCADE, related_name='inputs')
    student_groups = models.ManyToManyField(StudentGroup)
    teachers = models.ManyToManyField(Teacher)
    crossover_rate = models.FloatField(default=1.0)
    mutation_rate = models.FloatField(default=0.1)
    
    class Meta:
        db_table = 'timetable_inputs'