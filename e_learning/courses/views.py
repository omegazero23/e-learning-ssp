from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Course, Enrollment, Lesson, LessonProgress
from users.models import User
from users.forms import EmployeeCreationForm
from django.utils import timezone
import io
from django.core.files.base import ContentFile
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

def generate_certificate(user, course):
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    
    # Simple Certificate Design
    p.setFont("Helvetica-Bold", 30)
    p.drawCentredString(300, 600, "Certificate of Completion")
    
    p.setFont("Helvetica", 20)
    p.drawCentredString(300, 500, "This is to certify that")
    p.setFont("Helvetica-Bold", 25)
    p.drawCentredString(300, 450, user.get_full_name() or user.username)
    
    p.setFont("Helvetica", 20)
    p.drawCentredString(300, 400, "has successfully completed the course")
    p.setFont("Helvetica-Bold", 25)
    p.drawCentredString(300, 350, course.title)
    
    p.setFont("Helvetica", 15)
    p.drawCentredString(300, 250, f"Completed on: {timezone.now().strftime('%Y-%m-%d')}")
    
    p.showPage()
    p.save()
    
    buffer.seek(0)
    return buffer

@login_required
def company_dashboard(request):
    if not request.user.is_company():
        return redirect('dashboard')
    
    employees = User.objects.filter(company=request.user)
    employee_progress = []
    
    for employee in employees:
        enrollments = Enrollment.objects.filter(user=employee)
        progress_data = []
        for enrollment in enrollments:
            progress_data.append({
                'course': enrollment.course.title,
                'progress': enrollment.progress,
                'completed': enrollment.completed,
                'certificate_url': enrollment.certificate.url if enrollment.certificate else None
            })
        employee_progress.append({
            'employee': employee,
            'courses': progress_data
        })
        
    all_courses = Course.objects.all()
    
    context = {
        'employees': employees,
        'employee_progress': employee_progress,
        'all_courses': all_courses
    }
    return render(request, 'courses/company_dashboard.html', context)

@login_required
def create_employee(request):
    if not request.user.is_company():
        return redirect('dashboard')
        
    if request.method == 'POST':
        form = EmployeeCreationForm(request.POST)
        if form.is_valid():
            employee = form.save(commit=False)
            employee.company = request.user
            employee.save()
            messages.success(request, f'Employee {employee.username} created successfully.')
            return redirect('company_dashboard')
    else:
        form = EmployeeCreationForm()
        
    return render(request, 'courses/create_employee.html', {'form': form})

@login_required
def assign_course(request, employee_id):
    if not request.user.is_company():
        return redirect('dashboard')
        
    employee = get_object_or_404(User, id=employee_id, company=request.user)
    
    if request.method == 'POST':
        course_id = request.POST.get('course_id')
        course = get_object_or_404(Course, id=course_id)
        
        enrollment, created = Enrollment.objects.get_or_create(
            user=employee,
            course=course,
            defaults={'assigned_by': request.user}
        )
        
        if created:
            messages.success(request, f'Assigned {course.title} to {employee.username}')
            # Initialize lesson progress
            for lesson in course.lessons.all():
                LessonProgress.objects.create(enrollment=enrollment, lesson=lesson)
        else:
            messages.info(request, f'{employee.username} is already enrolled in {course.title}')
            
    return redirect('company_dashboard')

@login_required
def employee_course_list(request):
    if not request.user.is_employee():
        return redirect('dashboard')
        
    enrollments = Enrollment.objects.filter(user=request.user)
    context = {'enrollments': enrollments}
    return render(request, 'courses/employee_course_list.html', context)

@login_required
def course_detail(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    enrollment = get_object_or_404(Enrollment, user=request.user, course=course)
    lessons = course.lessons.all()
    
    # Get progress for each lesson
    lesson_progress_map = {lp.lesson_id: lp.completed for lp in enrollment.lesson_progress.all()}
    
    lesson_data = []
    for lesson in lessons:
        lesson_data.append({
            'lesson': lesson,
            'completed': lesson_progress_map.get(lesson.id, False)
        })
        
    context = {
        'course': course,
        'enrollment': enrollment,
        'lessons': lesson_data
    }
    return render(request, 'courses/course_detail.html', context)

@login_required
def lesson_detail(request, lesson_id):
    lesson = get_object_or_404(Lesson, id=lesson_id)
    # Ensure user is enrolled
    enrollment = get_object_or_404(Enrollment, user=request.user, course=lesson.course)
    
    # Get next lesson
    next_lesson = Lesson.objects.filter(course=lesson.course, order__gt=lesson.order).first()
    previous_lesson = Lesson.objects.filter(course=lesson.course, order__lt=lesson.order).last()
    
    lesson_progress = get_object_or_404(LessonProgress, enrollment=enrollment, lesson=lesson)
    
    if request.method == 'POST':
        # Mark as completed
        if not lesson_progress.completed:
            lesson_progress.completed = True
            lesson_progress.save()
            
            # Check if course is completed
            total_lessons = lesson.course.lessons.count()
            completed_lessons = enrollment.lesson_progress.filter(completed=True).count()
            
            if total_lessons == completed_lessons:
                enrollment.completed = True
                enrollment.completion_date = timezone.now()
                
                # Generate Certificate
                pdf_buffer = generate_certificate(request.user, lesson.course)
                enrollment.certificate.save(
                    f'certificate_{request.user.username}_{lesson.course.id}.pdf',
                    ContentFile(pdf_buffer.getvalue())
                )
                
                enrollment.save()
                messages.success(request, f'Congratulations! You have completed the course {lesson.course.title}. Certificate generated.')
                
        return redirect('lesson_detail', lesson_id=lesson.id)

    context = {
        'lesson': lesson,
        'next_lesson': next_lesson,
        'previous_lesson': previous_lesson,
        'is_completed': lesson_progress.completed
    }
    return render(request, 'courses/lesson_detail.html', context)

@login_required
def complete_lesson(request, lesson_id):
    # This view is redundant if using POST in lesson_detail, but good for direct action
    lesson = get_object_or_404(Lesson, id=lesson_id)
    enrollment = get_object_or_404(Enrollment, user=request.user, course=lesson.course)
    lesson_progress = get_object_or_404(LessonProgress, enrollment=enrollment, lesson=lesson)
    
    if not lesson_progress.completed:
        lesson_progress.completed = True
        lesson_progress.save()
        
        # Check course completion
        total_lessons = lesson.course.lessons.count()
        completed_lessons = enrollment.lesson_progress.filter(completed=True).count()
        
        if total_lessons == completed_lessons:
            enrollment.completed = True
            enrollment.completion_date = timezone.now()
            
            # Generate Certificate
            pdf_buffer = generate_certificate(request.user, lesson.course)
            enrollment.certificate.save(
                f'certificate_{request.user.username}_{lesson.course.id}.pdf',
                ContentFile(pdf_buffer.getvalue())
            )
            
            enrollment.save()
            messages.success(request, f'Course {lesson.course.title} completed! Certificate generated.')
            
    next_lesson = Lesson.objects.filter(course=lesson.course, order__gt=lesson.order).first()
    if next_lesson:
        return redirect('lesson_detail', lesson_id=next_lesson.id)
    else:
        return redirect('course_detail', course_id=lesson.course.id)
