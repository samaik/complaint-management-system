from django.contrib.auth.models import AbstractUser
from django.db import models


class ServicePlan(models.Model):
    name = models.CharField(max_length=100)
    data_allowance_gb = models.DecimalField(max_digits=6, decimal_places=2)
    call_allowance_minutes = models.IntegerField()
    sms_allowance = models.IntegerField()
    monthly_cost = models.DecimalField(max_digits=8, decimal_places=2)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class User(AbstractUser):
    ROLE_CUSTOMER = "customer"
    ROLE_AGENT = "agent"
    ROLE_ADMIN = "admin"
    ROLE_CHOICES = [
        (ROLE_CUSTOMER, "Customer"),
        (ROLE_AGENT, "Agent"),
        (ROLE_ADMIN, "Admin"),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_CUSTOMER)
    phone_number = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)

    @property
    def is_customer(self):
        return self.role == self.ROLE_CUSTOMER

    @property
    def is_agent(self):
        return self.role == self.ROLE_AGENT

    @property
    def is_admin(self):
        return self.role == self.ROLE_ADMIN

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.role})"


class CustomerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    account_reference = models.CharField(max_length=20, unique=True)
    plan = models.ForeignKey(
        ServicePlan, on_delete=models.SET_NULL, null=True, blank=True
    )
    account_balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    data_used_gb = models.DecimalField(max_digits=6, decimal_places=2, default=0.00)
    calls_used_minutes = models.IntegerField(default=0)
    sms_used = models.IntegerField(default=0)
    region = models.CharField(max_length=100, blank=True)
    last_payment_date = models.DateField(null=True, blank=True)
    last_payment_amount = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    join_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.account_reference} - {self.user.get_full_name()}"


class NetworkOutage(models.Model):
    STATUS_ACTIVE = "active"
    STATUS_RESOLVED = "resolved"
    STATUS_CHOICES = [
        (STATUS_ACTIVE, "Active"),
        (STATUS_RESOLVED, "Resolved"),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    affected_area = models.CharField(max_length=200)
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default=STATUS_ACTIVE
    )
    started_at = models.DateTimeField()
    resolved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.affected_area} ({self.status})"
