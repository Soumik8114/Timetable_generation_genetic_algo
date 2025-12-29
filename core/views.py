from rest_framework import viewsets, status
from rest_framework. decorators import action
from rest_framework.response import Response
from django.shortcuts import render
from django.utils import timezone
from .models import Teacher, StudentGroup, TimetableGeneration
from .serializers import (
    TeacherSerializer, StudentGroupSerializer, 
    TimetableGenerationSerializer, GenerateTimetableRequestSerializer
)
from .genetic_algorithm import TimeTableScheduler
import logging

logger = logging.getLogger(__name__)


class TeacherViewSet(viewsets.ModelViewSet):
    queryset = Teacher.objects.all()
    serializer_class = TeacherSerializer


class StudentGroupViewSet(viewsets.ModelViewSet):
    queryset = StudentGroup.objects.all()
    serializer_class = StudentGroupSerializer


class TimetableViewSet(viewsets.ModelViewSet):
    queryset = TimetableGeneration. objects.all()
    serializer_class = TimetableGenerationSerializer
    
    @action(detail=False, methods=['post'])
    def generate(self, request):
        """Generate timetable using genetic algorithm"""
        serializer = GenerateTimetableRequestSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        
        # Create generation record
        generation = TimetableGeneration.objects.create(
            user=request.user if request.user.is_authenticated else None,
            days_per_week=data['days_per_week'],
            hours_per_day=data['hours_per_day'],
            status='processing'
        )
        
        try:
            # Prepare data for scheduler
            student_groups = []
            for idx, sg in enumerate(data['student_groups']):
                student_groups. append({
                    'id': idx,
                    'name': sg['name'],
                    'subjects': sg['subjects'],
                    'hours': sg['hours']
                })
            
            teachers = []
            for idx, t in enumerate(data['teachers']):
                teachers.append({
                    'id': idx,
                    'name': t['name'],
                    'subjects': t. get('subjects', [t.get('subject', '')])
                })
            
            # Run genetic algorithm
            scheduler = TimeTableScheduler(
                student_groups=student_groups,
                teachers=teachers,
                days_per_week=data['days_per_week'],
                hours_per_day=data['hours_per_day'],
                population_size=data. get('population_size', 1000),
                max_generations=data.get('max_generations', 100)
            )
            
            best_chromosome, generations_used = scheduler.generate()
            
            if best_chromosome:
                timetable_data = scheduler.format_timetable(best_chromosome)
                
                generation.status = 'completed'
                generation.fitness_score = best_chromosome.fitness
                generation.result_data = timetable_data
                generation.completed_at = timezone.now()
                generation.save()
                
                return Response({
                    'success': True,
                    'generation_id': generation.id,
                    'fitness': best_chromosome.fitness,
                    'generations_used': generations_used,
                    'timetable': timetable_data
                }, status=status.HTTP_200_OK)
            else:
                generation.status = 'failed'
                generation.save()
                return Response({
                    'success': False,
                    'error': 'Could not generate timetable'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        except Exception as e:
            logger.error(f"Error generating timetable: {str(e)}")
            generation.status = 'failed'
            generation. save()
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=True, methods=['get'])
    def view_timetable(self, request, pk=None):
        """View generated timetable"""
        generation = self.get_object()
        
        if generation.status != 'completed':
            return Response({
                'error': 'Timetable generation not completed yet'
            }, status=status. HTTP_400_BAD_REQUEST)
        
        return Response({
            'timetable': generation.result_data,
            'fitness': generation.fitness_score,
            'created_at': generation.created_at
        })


def index(request):
    """Home page view"""
    return render(request, 'core/index.html')


def generate_form(request):
    """Form to generate timetable"""
    return render(request, 'core/generate.html')