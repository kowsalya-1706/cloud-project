from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q
from .models import Message
from users.models import SkillRequest

@login_required
def inbox(request):
    # Only show accepted connections
    connections = SkillRequest.objects.filter(
        Q(sender=request.user, status='accepted') |
        Q(receiver=request.user, status='accepted')
    )
    contacts = []
    for conn in connections:
        other = conn.receiver if conn.sender == request.user else conn.sender
        last_msg = Message.objects.filter(
            Q(sender=request.user, receiver=other) |
            Q(sender=other, receiver=request.user)
        ).last()
        contacts.append({'user': other, 'last_message': last_msg})

    return render(request, 'chat/inbox.html', {'contacts': contacts})

@login_required
def chat_room(request, username):
    other_user = get_object_or_404(User, username=username)

    # Check they are connected
    connected = SkillRequest.objects.filter(
        Q(sender=request.user, receiver=other_user, status='accepted') |
        Q(sender=other_user, receiver=request.user, status='accepted')
    ).exists()

    if not connected:
        return redirect('chat:inbox')

    messages = Message.objects.filter(
        Q(sender=request.user, receiver=other_user) |
        Q(sender=other_user, receiver=request.user)
    )

    # Build room name (consistent regardless of who opens it)
    ids = sorted([request.user.id, other_user.id])
    room_name = f'{ids[0]}_{ids[1]}'

    return render(request, 'chat/chat_room.html', {
        'other_user': other_user,
        'messages': messages,
        'room_name': room_name,
    })
