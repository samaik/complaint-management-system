import json
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from complaints.models import Complaint
from .models import CustomerProfile, NetworkOutage


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'accounts/login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def home_view(request):
    user = request.user
    if user.is_admin:
        return redirect('admin_dashboard')
    elif user.is_agent:
        return redirect('agent_dashboard')
    else:
        return redirect('customer_dashboard')


@login_required
def customer_dashboard(request):
    if not request.user.is_customer:
        messages.error(request, 'Access denied.')
        return redirect('home')
    try:
        profile = request.user.profile
    except CustomerProfile.DoesNotExist:
        profile = None

    complaints = Complaint.objects.filter(customer=request.user).order_by('-created_at')[:5]
    outages = NetworkOutage.objects.filter(status='active')

    return render(request, 'accounts/customer_dashboard.html', {
        'profile': profile,
        'complaints': complaints,
        'outages': outages,
    })


@login_required
def agent_dashboard(request):
    if not request.user.is_agent:
        messages.error(request, 'Access denied.')
        return redirect('home')
    assigned = Complaint.objects.filter(
        assigned_agent=request.user
    ).exclude(status='closed').order_by('created_at')

    escalated_count = assigned.filter(status='escalated').count()

    return render(request, 'accounts/agent_dashboard.html', {
        'complaints': assigned,
        'escalated_count': escalated_count,
        'now': timezone.now(),
    })


@login_required
def admin_dashboard(request):
    if not request.user.is_admin:
        messages.error(request, 'Access denied.')
        return redirect('home')

    from django.db.models import Count, Avg, F, ExpressionWrapper, DurationField
    from django.utils import timezone
    from datetime import timedelta

    all_complaints = Complaint.objects.all()

    status_counts = list(
        all_complaints.values('status').annotate(count=Count('id'))
    )
    category_counts = list(
        all_complaints.values('category').annotate(count=Count('id'))
    )

    # Average resolution time (open to resolved)
    resolved = all_complaints.filter(status__in=['resolved', 'closed'], resolved_at__isnull=False)
    avg_resolution = resolved.aggregate(
        avg=Avg(ExpressionWrapper(F('resolved_at') - F('created_at'), output_field=DurationField()))
    )['avg']
    avg_hours = round(avg_resolution.total_seconds() / 3600, 1) if avg_resolution else None

    # SLA breaches: open > 5 days
    sla_threshold = timezone.now() - timedelta(days=5)
    sla_breaches = all_complaints.filter(
        created_at__lt=sla_threshold
    ).exclude(status__in=['resolved', 'closed']).order_by('created_at')

    from accounts.models import User
    agents = User.objects.filter(role='agent')

    return render(request, 'accounts/admin_dashboard.html', {
        'total': all_complaints.count(),
        'status_counts': json.dumps(status_counts),
        'category_counts': json.dumps(category_counts),
        'avg_hours': avg_hours,
        'sla_breaches': sla_breaches,
        'agents': agents,
        'all_complaints': all_complaints.order_by('-created_at')[:20],
    })
