from django.contrib import admin
from .models import Complaint, ComplaintNote

@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer', 'category', 'status', 'assigned_agent', 'created_at']
    list_filter = ['status', 'category']
    search_fields = ['customer__username', 'description']

admin.site.register(ComplaintNote)
