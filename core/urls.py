from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .  import views

router = DefaultRouter()
router.register(r'teachers', views.TeacherViewSet)
router.register(r'student-groups', views.StudentGroupViewSet)
router.register(r'timetables', views.TimetableViewSet)

urlpatterns = [
    path('', views.index, name='index'),
    path('generate/', views.generate_form, name='generate_form'),
    path('api/', include(router.urls)),
]