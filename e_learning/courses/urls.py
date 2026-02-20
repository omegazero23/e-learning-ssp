from django.urls import path
from . import views

urlpatterns = [
    path('company/dashboard/', views.company_dashboard, name='company_dashboard'),
    path('company/create-employee/', views.create_employee, name='create_employee'),
    path('company/assign/<int:employee_id>/', views.assign_course, name='assign_course'),
    path('my-courses/', views.employee_course_list, name='employee_course_list'),
    path('course/<int:course_id>/', views.course_detail, name='course_detail'),
    path('lesson/<int:lesson_id>/', views.lesson_detail, name='lesson_detail'),
    path('lesson/<int:lesson_id>/complete/', views.complete_lesson, name='complete_lesson'),
]