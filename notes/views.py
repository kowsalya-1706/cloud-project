from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q
from .models import Note
from users.models import SkillRequest

@login_required
def my_notes(request):
    notes = Note.objects.filter(author=request.user)
    shared = Note.objects.filter(shared_with=request.user)
    return render(request, 'notes/my_notes.html', {
        'notes': notes,
        'shared': shared,
    })

@login_required
def create_note(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        content = request.POST.get('content', '').strip()
        is_public = request.POST.get('is_public') == 'on'
        share_with = request.POST.getlist('share_with')

        if title and content:
            note = Note.objects.create(
                author=request.user,
                title=title,
                content=content,
                is_public=is_public,
            )
            if share_with:
                users = User.objects.filter(username__in=share_with)
                note.shared_with.set(users)
            return redirect('notes:my_notes')

    # Get connections to share with
    connections = SkillRequest.objects.filter(
        Q(sender=request.user, status='accepted') |
        Q(receiver=request.user, status='accepted')
    )
    contacts = []
    for conn in connections:
        other = conn.receiver if conn.sender == request.user else conn.sender
        contacts.append(other)

    return render(request, 'notes/create_note.html', {'contacts': contacts})

@login_required
def edit_note(request, note_id):
    note = get_object_or_404(Note, id=note_id, author=request.user)

    if request.method == 'POST':
        note.title = request.POST.get('title', '').strip()
        note.content = request.POST.get('content', '').strip()
        note.is_public = request.POST.get('is_public') == 'on'
        share_with = request.POST.getlist('share_with')
        note.save()
        if share_with:
            users = User.objects.filter(username__in=share_with)
            note.shared_with.set(users)
        return redirect('notes:my_notes')

    connections = SkillRequest.objects.filter(
        Q(sender=request.user, status='accepted') |
        Q(receiver=request.user, status='accepted')
    )
    contacts = []
    for conn in connections:
        other = conn.receiver if conn.sender == request.user else conn.sender
        contacts.append(other)

    return render(request, 'notes/edit_note.html', {
        'note': note,
        'contacts': contacts,
    })

@login_required
def view_note(request, note_id):
    note = get_object_or_404(Note, id=note_id)
    if note.author != request.user and request.user not in note.shared_with.all() and not note.is_public:
        return redirect('notes:my_notes')
    return render(request, 'notes/view_note.html', {'note': note})

@login_required
def delete_note(request, note_id):
    note = get_object_or_404(Note, id=note_id, author=request.user)
    if request.method == 'POST':
        note.delete()
    return redirect('notes:my_notes')
