from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import User

@login_required
def dashboard(request):
    user = request.user
    if user.is_admin():
        return redirect('/admin/')
    elif user.is_company():
        return redirect('company_dashboard')
    elif user.is_employee():
        return redirect('employee_course_list')
    return render(request, 'users/dashboard.html')

