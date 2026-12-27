from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


# UserAdmin saves passwords as hash
@admin.register(User)
class MyUserAdmin(UserAdmin):
    list_display = ['email', 'name', 'phone', 'role', 'is_active']
    list_filter = ['role', 'is_active']
    search_fields = ['email', 'name', 'phone']
    ordering = ['email']

    # boxes on the edit page
    fieldsets = [
        (None, {'fields': ['email', 'password']}),
        ('Details', {'fields': ['name', 'phone', 'role']}),
        ('Permissions', {'fields': ['is_active', 'is_superuser', 'groups',
                                    'user_permissions']}),
    ]

    # boxes on the add page
    add_fieldsets = [
        (None, {'fields': ['name', 'email', 'phone', 'role',
                           'password1', 'password2']}),
    ]
