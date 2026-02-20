from django.contrib import admin
from .models import Course, Lesson, Enrollment, LessonProgress

# Register your models here.
@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_at', 'updated_at')
    search_fields = ('title', 'description')

@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'order')
    list_filter = ('course',)
    search_fields = ('title', 'content')

@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('user', 'course', 'assigned_by', 'enrolled_at', 'completed', 'progress_display')
    list_filter = ('completed', 'course', 'assigned_by')
    search_fields = ('user__username', 'course__title')
    
    def progress_display(self, obj):
        return f"{obj.progress}%"
    progress_display.short_description = 'Progress'

@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin):
    list_display = ('enrollment', 'lesson', 'completed', 'completed_at')
    list_filter = ('completed', 'lesson__course')
