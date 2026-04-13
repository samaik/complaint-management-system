from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, CustomerProfile, ServicePlan, NetworkOutage

admin.site.register(User, UserAdmin)
admin.site.register(CustomerProfile)
admin.site.register(ServicePlan)
admin.site.register(NetworkOutage)
