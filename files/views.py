from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q
from .models import SharedFile
from users.models import SkillRequest

@login_required
def file_inbox(request):
    received = SharedFile.objects.filter(receiver=request.user)
    sent = SharedFile.objects.filter(sender=request.user)
    return render(request, 'files/inbox.html', {
        'received': received,
        'sent': sent,
    })

@login_required
def send_file(request, username):
    receiver = get_object_or_404(User, username=username)

    connected = SkillRequest.objects.filter(
        Q(sender=request.user, receiver=receiver, status='accepted') |
        Q(sender=receiver, receiver=request.user, status='accepted')
    ).exists()

    if not connected:
        return redirect('files:inbox')

    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '')
        uploaded_file = request.FILES.get('file')

        if uploaded_file and title:
            ext = uploaded_file.name.split('.')[-1].lower()
            if ext == 'pdf':
                file_type = 'pdf'
            elif ext in ['doc', 'docx']:
                file_type = 'doc'
            elif ext in ['png', 'jpg', 'jpeg', 'gif']:
                file_type = 'image'
            else:
                file_type = 'other'

            SharedFile.objects.create(
                sender=request.user,
                receiver=receiver,
                file=uploaded_file,
                file_type=file_type,
                title=title,
                description=description,
            )

            # Send notification
            from notifications.models import Notification
            Notification.objects.create(
                recipient=receiver,
                sender=request.user,
                notif_type='file',
                message=f"{request.user.username} shared a file: {title}",
                link="/files/",
            )

            return redirect('files:inbox')

    return render(request, 'files/send_file.html', {'receiver': receiver})

@login_required
def my_files(request):
    connections = SkillRequest.objects.filter(
        Q(sender=request.user, status='accepted') |
        Q(receiver=request.user, status='accepted')
    )
    contacts = []
    for conn in connections:
        other = conn.receiver if conn.sender == request.user else conn.sender
        contacts.append(other)

    files = SharedFile.objects.filter(
        Q(sender=request.user) | Q(receiver=request.user)
    )

    return render(request, 'files/my_files.html', {
        'files': files,
        'contacts': contacts,
    })