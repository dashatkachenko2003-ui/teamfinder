from django.contrib.auth import (
    authenticate,
    get_user_model,
    login,
    logout,
    update_session_auth_hash,
)
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404

from projects.models import Project
from .forms import (
    ChangePasswordForm,
    EditProfileForm,
    LoginForm,
    RegistrationForm,
)
from .models import Skill

User = get_user_model()


def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('users:login')
    else:
        form = RegistrationForm()

    return render(request, 'users/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']

            user = authenticate(request, username=email, password=password)
            if user is not None:
                login(request, user)
                return redirect('projects:project_list')
            else:
                form.add_error(None, 'Неверный email или пароль')
    else:
        form = LoginForm()

    return render(request, 'users/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('projects:project_list')


def user_detail(request, pk):
    profile_user = get_object_or_404(User, pk=pk)

    user_projects = Project.objects.filter(
        owner=profile_user).order_by('-created_at')

    return render(request, 'users/user_detail.html', {
        'user': profile_user,
        'projects': user_projects,
    })


def users_list(request):
    all_users = User.objects.all().order_by('-id')

    all_skills = Skill.objects.all()

    active_skill = request.GET.get('skill')
    if active_skill:
        all_users = all_users.filter(skills__name=active_skill)

    paginator = Paginator(all_users, 12)
    page_number = request.GET.get('page')
    page = paginator.get_page(page_number)

    return render(request, 'users/participants.html', {
        'participants': page,
        'all_skills': all_skills,
        'active_skill': active_skill,
    })


@login_required
def edit_profile(request):
    if request.method == 'POST':
        form = EditProfileForm(
            request.POST,
            request.FILES,
            instance=request.user,
            current_user=request.user,
        )
        if form.is_valid():
            form.save()
            return redirect('users:user_detail', pk=request.user.pk)
    else:
        form = EditProfileForm(instance=request.user,
                               current_user=request.user)

    return render(request, 'users/edit_profile.html', {'form': form})


@login_required
def change_password(request):
    if request.method == 'POST':
        form = ChangePasswordForm(request.user, request.POST)
        if form.is_valid():
            form.save()
            update_session_auth_hash(request, form.user)
            return redirect('users:user_detail', pk=request.user.pk)
    else:
        form = ChangePasswordForm(request.user)

    return render(request, 'users/change_password.html', {'form': form})


def skills_autocomplete(request):

    q = request.GET.get('q', '')

    skills = Skill.objects.filter(name__istartswith=q).order_by('name')[:10]

    result = []
    for skill in skills:
        result.append({'id': skill.id, 'name': skill.name})

    return JsonResponse(result, safe=False)


@login_required
def skill_add(request, pk):

    if request.method != 'POST':
        return JsonResponse({'error': 'Только POST'}, status=405)

    profile_user = get_object_or_404(User, pk=pk)

    if request.user.pk != profile_user.pk:
        return JsonResponse({'error': 'Нет прав'}, status=403)

    skill_id = request.POST.get('skill_id')
    name = request.POST.get('name', '').strip()

    created = False
    added = False

    if skill_id:
        skill = get_object_or_404(Skill, pk=skill_id)
    elif name:
        skill, created = Skill.objects.get_or_create(name=name)
    else:
        return JsonResponse(
            {'error': 'Не передан ни skill_id, ни name'}, status=400)

    if not profile_user.skills.filter(pk=skill.pk).exists():
        profile_user.skills.add(skill)
        added = True

    return JsonResponse({
        'skill_id': skill.pk,
        'created': created,
        'added': added,       
    })


@login_required
def skill_remove(request, pk, skill_pk):

    if request.method != 'POST':
        return JsonResponse({'error': 'Только POST'}, status=405)

    profile_user = get_object_or_404(User, pk=pk)

    if request.user.pk != profile_user.pk:
        return JsonResponse({'error': 'Нет прав'}, status=403)

    skill = get_object_or_404(Skill, pk=skill_pk)

    if not profile_user.skills.filter(pk=skill.pk).exists():
        return JsonResponse(
            {'error': 'Такого навыка нет у пользователя'}, status=404)

    profile_user.skills.remove(skill)

    return JsonResponse({'status': 'ok'})
