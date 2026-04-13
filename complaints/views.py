from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Complaint, ComplaintNote
from accounts.models import User


@login_required
def complaint_list(request):
    user = request.user
    if user.is_customer:
        complaints = Complaint.objects.filter(customer=user).order_by('-created_at')
    elif user.is_agent:
        complaints = Complaint.objects.filter(assigned_agent=user).order_by('created_at')
    else:
        complaints = Complaint.objects.all().order_by('-created_at')

    status_filter = request.GET.get('status')
    category_filter = request.GET.get('category')
    if status_filter:
        complaints = complaints.filter(status=status_filter)
    if category_filter:
        complaints = complaints.filter(category=category_filter)

    return render(request, 'complaints/list.html', {
        'complaints': complaints,
        'status_choices': Complaint.STATUS_CHOICES,
        'category_choices': Complaint.CATEGORY_CHOICES,
        'current_status': status_filter,
        'current_category': category_filter,
    })


@login_required
def complaint_detail(request, pk):
    complaint = get_object_or_404(Complaint, pk=pk)
    user = request.user

    # Access control
    if user.is_customer and complaint.customer != user:
        messages.error(request, 'Access denied.')
        return redirect('complaint_list')

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add_note' and not user.is_customer:
            content = request.POST.get('content', '').strip()
            if content:
                ComplaintNote.objects.create(complaint=complaint, author=user, content=content)
                messages.success(request, 'Note added.')

        elif action == 'update_status' and not user.is_customer:
            new_status = request.POST.get('status')
            valid_statuses = [s[0] for s in Complaint.STATUS_CHOICES]

            if user.is_agent:
                # Agents can only move forward (except escalate)
                current_idx = Complaint.STATUS_ORDER.index(complaint.status) if complaint.status in Complaint.STATUS_ORDER else 0
                new_idx = Complaint.STATUS_ORDER.index(new_status) if new_status in Complaint.STATUS_ORDER else -1
                if new_status == Complaint.STATUS_ESCALATED or new_idx > current_idx:
                    if new_status == Complaint.STATUS_ESCALATED:
                        complaint.escalation_reason = request.POST.get('escalation_reason', '')
                    complaint.status = new_status
                    complaint.save()
                    messages.success(request, f'Status updated to {complaint.get_status_display()}.')
                else:
                    messages.error(request, 'Agents can only move complaints forward.')
            elif user.is_admin:
                if new_status in valid_statuses:
                    if new_status == Complaint.STATUS_ESCALATED:
                        complaint.escalation_reason = request.POST.get('escalation_reason', '')
                    complaint.status = new_status
                    complaint.save()
                    messages.success(request, f'Status updated to {complaint.get_status_display()}.')

        elif action == 'assign_agent' and user.is_admin:
            agent_id = request.POST.get('agent_id')
            if agent_id:
                try:
                    agent = User.objects.get(pk=agent_id, role='agent')
                    complaint.assigned_agent = agent
                    if complaint.status == Complaint.STATUS_OPEN:
                        complaint.status = Complaint.STATUS_IN_PROGRESS
                    complaint.save()
                    messages.success(request, f'Assigned to {agent.get_full_name()}.')
                except User.DoesNotExist:
                    messages.error(request, 'Agent not found.')

        elif action == 'resolution_notes' and not user.is_customer:
            notes = request.POST.get('resolution_notes', '').strip()
            complaint.resolution_notes = notes
            complaint.save()
            messages.success(request, 'Resolution notes saved.')

        return redirect('complaint_detail', pk=pk)

    agents = User.objects.filter(role='agent') if user.is_admin else None
    notes = complaint.notes.all()

    return render(request, 'complaints/detail.html', {
        'complaint': complaint,
        'notes': notes,
        'agents': agents,
        'status_choices': Complaint.STATUS_CHOICES,
        'status_order': Complaint.STATUS_ORDER,
    })


@login_required
def complaint_create(request):
    if not request.user.is_customer:
        messages.error(request, 'Only customers can submit complaints.')
        return redirect('complaint_list')

    if request.method == 'POST':
        category = request.POST.get('category')
        description = request.POST.get('description', '').strip()
        if category and description:
            complaint = Complaint.objects.create(
                customer=request.user,
                category=category,
                description=description,
            )
            messages.success(request, f'Complaint #{complaint.pk} submitted successfully.')
            return redirect('complaint_detail', pk=complaint.pk)
        else:
            messages.error(request, 'Please fill in all fields.')

    return render(request, 'complaints/create.html', {
        'category_choices': Complaint.CATEGORY_CHOICES,
    })
