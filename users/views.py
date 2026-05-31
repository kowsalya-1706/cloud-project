from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q
from .models import Profile, SkillRequest
from django.contrib.auth.forms import UserCreationForm 
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.get_or_create(user=user)
            messages.success(request, 'Account created! Please login.')
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'users/register.html', {'form': form}) 
def home(request):
    return render(request, 'users/home.html')

@login_required
def browse(request):
    query = request.GET.get('q', '')
    users = User.objects.exclude(id=request.user.id).select_related('profile')

    if query:
        users = users.filter(
            Q(profile__skills_offered__icontains=query) |
            Q(profile__skills_wanted__icontains=query) |
            Q(username__icontains=query)
        )

    sent = SkillRequest.objects.filter(sender=request.user).values_list('receiver_id', 'status')
    received = SkillRequest.objects.filter(receiver=request.user).values_list('sender_id', 'status')
    sent_map = {uid: status for uid, status in sent}
    received_map = {uid: status for uid, status in received}

    return render(request, 'users/browse.html', {
        'users': users,
        'query': query,
        'sent_map': sent_map,
        'received_map': received_map,
    })

@login_required
def send_request(request, user_id):
    receiver = get_object_or_404(User, id=user_id)
    if receiver == request.user:
        messages.error(request, "You can't connect with yourself.")
        return redirect('users:browse')
    obj, created = SkillRequest.objects.get_or_create(
        sender=request.user,
        receiver=receiver,
        defaults={'message': request.POST.get('message', '')}
    )
    if created:
        messages.success(request, f"Request sent to {receiver.username}!")
    else:
        messages.info(request, "Request already sent.")
    return redirect('users:browse')

@login_required
def my_requests(request):
    received = SkillRequest.objects.filter(receiver=request.user).select_related('sender', 'sender__profile')
    sent = SkillRequest.objects.filter(sender=request.user).select_related('receiver', 'receiver__profile')
    return render(request, 'users/requests.html', {'received': received, 'sent': sent})

@login_required
def respond_request(request, request_id, action):
    from notifications.models import Notification
    skill_request = get_object_or_404(SkillRequest, id=request_id, receiver=request.user)
    if action == 'accept':
        skill_request.status = 'accepted'
        messages.success(request, f"You accepted {skill_request.sender.username}'s request!")
        Notification.objects.create(
            recipient=skill_request.sender,
            sender=request.user,
            notif_type='accepted',
            message=f"{request.user.username} accepted your skill swap request!",
            link=f"/chat/{request.user.username}/",
        )
    elif action == 'reject':
        skill_request.status = 'rejected'
        messages.info(request, "Request rejected.")
    skill_request.save()
    return redirect('users:requests')

@login_required
def profile_view(request, username=None):
    if username:
        profile_user = get_object_or_404(User, username=username)
    else:
        profile_user = request.user

    profile, _ = Profile.objects.get_or_create(user=profile_user)

    connection = None
    if request.user != profile_user:
        connection = SkillRequest.objects.filter(
            Q(sender=request.user, receiver=profile_user) |
            Q(sender=profile_user, receiver=request.user)
        ).first()

    if request.method == 'POST' and request.user == profile_user:
        profile.bio = request.POST.get('bio', '')
        profile.skills_offered = request.POST.get('skills_offered', '')
        profile.skills_wanted = request.POST.get('skills_wanted', '')
        profile.location = request.POST.get('location', '')
        if 'avatar' in request.FILES:
            profile.avatar = request.FILES['avatar']
        profile.save()
        messages.success(request, 'Profile updated!')
        return redirect('users:profile')

    return render(request, 'users/profile.html', {
        'profile_user': profile_user,
        'profile': profile,
        'connection': connection,
    })
@login_required
def advanced_search(request):
    query = request.GET.get('q', '')
    skill_filter = request.GET.get('skill', '')
    location_filter = request.GET.get('location', '')

    users = User.objects.exclude(id=request.user.id).select_related('profile')

    if query:
        users = users.filter(
            Q(profile__skills_offered__icontains=query) |
            Q(profile__skills_wanted__icontains=query) |
            Q(username__icontains=query)
        )

    if skill_filter:
        users = users.filter(profile__skills_offered__icontains=skill_filter)

    if location_filter:
        users = users.filter(profile__location__icontains=location_filter)

    # Get all unique locations for filter dropdown
    locations = Profile.objects.exclude(location='').values_list('location', flat=True).distinct()

    sent = SkillRequest.objects.filter(sender=request.user).values_list('receiver_id', 'status')
    sent_map = {uid: status for uid, status in sent}

    return render(request, 'users/advanced_search.html', {
        'users': users,
        'query': query,
        'skill_filter': skill_filter,
        'location_filter': location_filter,
        'locations': locations,
        'sent_map': sent_map,
    })


@login_required
def skill_matches(request):
    user_profile = Profile.objects.get(user=request.user)

    # What I want to learn
    skills_wanted = [s.strip().lower() for s in user_profile.skills_wanted.split(',') if s.strip()]
    # What I can teach
    skills_offered = [s.strip().lower() for s in user_profile.skills_offered.split(',') if s.strip()]

    all_users = User.objects.exclude(id=request.user.id).select_related('profile')

    matches = []
    for other in all_users:
        try:
            other_profile = other.profile
        except:
            continue

        other_offered = [s.strip().lower() for s in other_profile.skills_offered.split(',') if s.strip()]
        other_wanted = [s.strip().lower() for s in other_profile.skills_wanted.split(',') if s.strip()]

        # They offer what I want
        they_can_teach = [s for s in skills_wanted if any(s in o for o in other_offered)]
        # I offer what they want
        i_can_teach = [s for s in skills_offered if any(s in w for w in other_wanted)]

        if they_can_teach or i_can_teach:
            total = len(skills_wanted) + len(skills_offered)
            score = int(((len(they_can_teach) + len(i_can_teach)) / max(total, 1)) * 100)
            matches.append({
                'user': other,
                'profile': other_profile,
                'they_can_teach': they_can_teach,
                'i_can_teach': i_can_teach,
                'score': score,
            })

    matches.sort(key=lambda x: x['score'], reverse=True)

    sent = SkillRequest.objects.filter(sender=request.user).values_list('receiver_id', 'status')
    sent_map = {uid: status for uid, status in sent}

    return render(request, 'users/skill_matches.html', {
        'matches': matches,
        'sent_map': sent_map,
        'skills_wanted': skills_wanted,
        'skills_offered': skills_offered,
    })