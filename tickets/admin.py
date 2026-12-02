from django.contrib import admin
from .models import Ticket, UserProfile


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'category',
        'priority',
        'status',
        'created_by',
        'assigned_to',
        
    )

    list_filter = (
        'priority',
        'status',
        'category',
    )

    search_fields = (
        'title',
        'description',
    )


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'role',
    )

    list_filter = (
        'role',
    )

    search_fields = (
        'user__username',
    )