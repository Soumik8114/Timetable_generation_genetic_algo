from rest_framework import serializers
from .models import Teacher, StudentGroup, TimetableGeneration


class TeacherSerializer(serializers.ModelSerializer):
    class Meta:
        model = Teacher
        fields = ['id', 'name', 'subject']


class StudentGroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentGroup
        fields = ['id', 'name', 'subjects', 'hours']


class TimetableGenerationSerializer(serializers.ModelSerializer):
    class Meta:
        model = TimetableGeneration
        fields = ['id', 'days_per_week', 'hours_per_day', 'status', 
                  'fitness_score', 'result_data', 'created_at', 'completed_at']
        read_only_fields = ['status', 'fitness_score', 'result_data', 'created_at', 'completed_at']


class GenerateTimetableRequestSerializer(serializers.Serializer):
    days_per_week = serializers. IntegerField(default=5, min_value=1, max_value=7)
    hours_per_day = serializers.IntegerField(default=6, min_value=1, max_value=12)
    student_groups = serializers.ListField(
        child=serializers.DictField()
    )
    teachers = serializers.ListField(
        child=serializers.DictField()
    )
    population_size = serializers.IntegerField(default=1000, min_value=100)
    max_generations = serializers.IntegerField(default=100, min_value=10)