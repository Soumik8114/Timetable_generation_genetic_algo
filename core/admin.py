from django. contrib import admin
from .models import Teacher, StudentGroup, TimetableGeneration, TimetableInput

@admin.register(Teacher)
class TeacherAdmin(admin. ModelAdmin):
    list_display = ['name', 'subject', 'assigned']
    search_fields = ['name', 'subject']

@admin.register(StudentGroup)
class StudentGroupAdmin(admin.ModelAdmin):
    list_display = ['name', 'nosubject']
    search_fields = ['name']

@admin.register(TimetableGeneration)
class TimetableGenerationAdmin(admin. ModelAdmin):
    list_display = ['id', 'status', 'fitness_score', 'created_at', 'completed_at']
    list_filter = ['status', 'created_at']
    readonly_fields = ['created_at', 'completed_at']