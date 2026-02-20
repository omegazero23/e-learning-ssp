from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ADMINISTRADOR = 'admin'
    EMPRESA = 'empresa'
    EMPLEADO = 'empleado'
    
    ROLE_CHOICES = [
        (ADMINISTRADOR, 'Administrador'),
        (EMPRESA, 'Empresa'),
        (EMPLEADO, 'Empleado'),
    ]
    
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default=EMPLEADO)
    company = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='employees', limit_choices_to={'role': EMPRESA})

    def is_admin(self):
        return self.role == self.ADMINISTRADOR or self.is_superuser

    def is_company(self):
        return self.role == self.EMPRESA

    def is_employee(self):
        return self.role == self.EMPLEADO
