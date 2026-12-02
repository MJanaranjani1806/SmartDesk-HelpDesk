


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Ticket
from .forms import TicketForm, TicketStatusForm


def get_user_ticket(request, pk):
    if request.user.is_superuser:
        return get_object_or_404(Ticket, pk=pk)

    return get_object_or_404(
        Ticket,
        pk=pk,
        created_by=request.user
    )


@login_required
def ticket_list(request):

    if request.user.is_superuser:
        tickets = Ticket.objects.all().order_by('-created_at')
    else:
        tickets = Ticket.objects.filter(
            created_by=request.user
        ).order_by('-created_at')

    open_count = tickets.filter(status='Pending').count()
    high_count = tickets.filter(priority='High').count()
    in_progress_count = tickets.filter(status='In Progress').count()
    resolved_count = tickets.filter(status='Resolved').count()

    return render(request, 'tickets/ticket_list.html', {
        'tickets': tickets,
        'open_count': open_count,
        'high_count': high_count,
        'in_progress_count': in_progress_count,
        'resolved_count': resolved_count
    })


@login_required
def ticket_create(request):

    if request.method == 'POST':
        form = TicketForm(request.POST)

        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.created_by = request.user
            ticket.save()

            messages.success(request, 'Ticket created successfully!')
            return redirect('ticket_list')

    else:
        form = TicketForm()

    return render(request, 'tickets/ticket_form.html', {
        'form': form
    })


@login_required
def ticket_detail(request, pk):
    ticket = get_user_ticket(request, pk)

    return render(request, 'tickets/ticket_detail.html', {
        'ticket': ticket
    })


@login_required
def ticket_edit(request, pk):
    ticket = get_user_ticket(request, pk)

    if request.method == 'POST':
        form = TicketForm(request.POST, instance=ticket)

        if form.is_valid():
            form.save()
            messages.success(request, 'Ticket updated successfully!')
            return redirect('ticket_detail', pk=ticket.pk)

    else:
        form = TicketForm(instance=ticket)

    return render(request, 'tickets/ticket_edit.html', {
        'form': form,
        'ticket': ticket
    })


@login_required
def ticket_delete(request, pk):
    ticket = get_user_ticket(request, pk)

    if request.method == 'POST':
        ticket.delete()
        messages.success(request, 'Ticket deleted successfully!')
        return redirect('ticket_list')

    return render(request, 'tickets/ticket_delete.html', {
        'ticket': ticket
    })


def register(request):

    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save(commit=False)
            user.is_staff = False
            user.is_superuser = False
            user.save()

            messages.success(
                request,
                'Account created successfully! You can now log in.'
            )
            return redirect('login')

    else:
        form = UserCreationForm()

    return render(request, 'register.html', {
        'form': form
    })


@login_required
def admin_dashboard(request):

    if not request.user.is_superuser:
        messages.error(request, 'Admin access only!')
        return redirect('ticket_list')

    customers = User.objects.filter(
        is_superuser=False
    ).order_by('-date_joined')

    # Search
    search_query = request.GET.get('search', '')

    # Filters
    status_filter = request.GET.get('status', '')
    priority_filter = request.GET.get('priority', '')

    all_tickets = Ticket.objects.all().order_by('-created_at')

    # Search by title or customer username
    if search_query:
        from django.db.models import Q

        all_tickets = all_tickets.filter(
            Q(title__icontains=search_query) |
            Q(created_by__username__icontains=search_query)
        )

    # Filter by status
    if status_filter:
        all_tickets = all_tickets.filter(
            status=status_filter
        )

    # Filter by priority
    if priority_filter:
        all_tickets = all_tickets.filter(
            priority=priority_filter
        )

    total_customers = customers.count()
    total_tickets = Ticket.objects.count()

    pending_tickets = Ticket.objects.filter(
        status='Pending'
    ).count()

    resolved_tickets = Ticket.objects.filter(
        status='Resolved'
    ).count()

    return render(request, 'tickets/admin_dashboard.html', {
        'customers': customers,
        'total_customers': total_customers,
        'total_tickets': total_tickets,
        'pending_tickets': pending_tickets,
        'resolved_tickets': resolved_tickets,
        'all_tickets': all_tickets,
        'search_query': search_query,
        'status_filter': status_filter,
        'priority_filter': priority_filter,
    })

@login_required
def update_ticket_status(request, pk):

    if not request.user.is_superuser:
        messages.error(request, 'Admin access only!')
        return redirect('ticket_list')

    if request.method == 'POST':
        ticket = get_object_or_404(Ticket, pk=pk)
        form = TicketStatusForm(request.POST, instance=ticket)

        if form.is_valid():
            form.save()
            messages.success(request, 'Ticket status updated successfully!')
        else:
            messages.error(request, 'Unable to update ticket status!')

    return redirect('admin_dashboard')