from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q, Count
from users.models import SkillRequest
from chat.models import Message
from files.models import SharedFile
from notes.models import Note
from notifications.models import Notification

@login_required
def dashboard(request):
    user = request.user

    # Connections
    connections = SkillRequest.objects.filter(
        Q(sender=user, status='accepted') |
        Q(receiver=user, status='accepted')
    )
    total_connections = connections.count()

    contacts = []
    for conn in connections:
        other = conn.receiver if conn.sender == user else conn.sender
        contacts.append(other)

    # Messages
    total_messages = Message.objects.filter(
        Q(sender=user) | Q(receiver=user)
    ).count()

    # Files
    total_files_sent = SharedFile.objects.filter(sender=user).count()
    total_files_received = SharedFile.objects.filter(receiver=user).count()

    # Notes
    total_notes = Note.objects.filter(author=user).count()
    shared_notes = Note.objects.filter(shared_with=user).count()

    # Pending requests
    pending_received = SkillRequest.objects.filter(receiver=user, status='pending').count()
    pending_sent = SkillRequest.objects.filter(sender=user, status='pending').count()

    # Recent activity (last 10 notifications)
    recent_activity = Notification.objects.filter(recipient=user).order_by('-created_at')[:10]

    # Recent messages
    recent_messages = Message.objects.filter(
        Q(sender=user) | Q(receiver=user)
    ).order_by('-timestamp')[:5]

    # Top connections (most messaged)
    top_contacts = []
    for contact in contacts[:5]:
        msg_count = Message.objects.filter(
            Q(sender=user, receiver=contact) |
            Q(sender=contact, receiver=user)
        ).count()
        top_contacts.append({'user': contact, 'messages': msg_count})
    top_contacts.sort(key=lambda x: x['messages'], reverse=True)

    return render(request, 'dashboard/dashboard.html', {
        'total_connections': total_connections,
        'total_messages': total_messages,
        'total_files_sent': total_files_sent,
        'total_files_received': total_files_received,
        'total_notes': total_notes,
        'shared_notes': shared_notes,
        'pending_received': pending_received,
        'pending_sent': pending_sent,
        'recent_activity': recent_activity,
        'recent_messages': recent_messages,
        'top_contacts': top_contacts,
        'contacts': contacts,
    })