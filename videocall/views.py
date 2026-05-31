from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q
from users.models import SkillRequest

@login_required
def call_room(request, username):
    other_user = get_object_or_404(User, username=username)

    connected = SkillRequest.objects.filter(
        Q(sender=request.user, receiver=other_user, status='accepted') |
        Q(sender=other_user, receiver=request.user, status='accepted')
    ).exists()

    if not connected:
        return redirect('users:browse')

    users_sorted = sorted([request.user.username, other_user.username])
    room_name = f"{users_sorted[0]}_{users_sorted[1]}"

    call_type = request.GET.get('type', 'video')

    return render(request, 'videocall/call_room.html', {
        'other_user': other_user,
        'room_name': room_name,
        'call_type': call_type,
    })