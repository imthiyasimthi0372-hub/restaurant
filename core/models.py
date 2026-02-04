from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom User model with role-based access."""
    
    ROLE_SUPER_ADMIN = 'super_admin'
    ROLE_OWNER = 'owner'
    ROLE_STAFF = 'staff'
    
    ROLE_CHOICES = [
        (ROLE_SUPER_ADMIN, 'Super Admin'),
        (ROLE_OWNER, 'Restaurant Owner'),
        (ROLE_STAFF, 'Staff'),
    ]
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_STAFF)
    phone = models.CharField(max_length=15, blank=True, null=True)
    profile_image = models.ImageField(upload_to='profiles/', blank=True, null=True)
    
    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
    
    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"
    
    @property
    def is_super_admin(self):
        return self.role == self.ROLE_SUPER_ADMIN
    
    @property
    def is_owner(self):
        return self.role == self.ROLE_OWNER
    
    @property
    def is_staff_member(self):
        return self.role == self.ROLE_STAFF
