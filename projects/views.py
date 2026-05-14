from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404

from .forms import ProjectForm
from .models import Project


def project_list(request):
    all_projects = Project.objects.all().order_by('-created_at')

    paginator = Paginator(all_projects, 12)
    page_number = request.GET.get('page')
    page = paginator.get_page(page_number)

    return render(request, 'projects/project_list.html', {'projects': page})


def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)

    is_participant = False
    if request.user.is_authenticated:
        is_participant = project.participants.filter(
            pk=request.user.pk).exists()

    return render(request, 'projects/project_detail.html', {
        'project': project,
        'is_participant': is_participant,
    })


@login_required
def create_project(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()
            project.participants.add(request.user)
            return redirect('projects:project_detail', pk=project.pk)
    else:
        form = ProjectForm()

    return render(request, 'projects/create_project.html', {
        'form': form,
        'is_edit': False,
    })


@login_required
def edit_project(request, pk):
    project = get_object_or_404(Project, pk=pk, owner=request.user)

    if request.method == 'POST':
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            return redirect('projects:project_detail', pk=project.pk)
    else:
        form = ProjectForm(instance=project)

    return render(request, 'projects/create_project.html', {
        'form': form,
        'is_edit': True,
    })


@login_required
def toggle_participate(request, pk):
    if request.method != 'POST':
        return JsonResponse({'error': 'Только POST'}, status=405)

    project = get_object_or_404(Project, pk=pk)

    if project.participants.filter(pk=request.user.pk).exists():
        project.participants.remove(request.user)
        participating = False
    else:
        project.participants.add(request.user)
        participating = True

    return JsonResponse({'status': 'ok', 'participating': participating})


@login_required
def complete_project(request, pk):
    if request.method != 'POST':
        return JsonResponse({'error': 'Только POST'}, status=405)

    project = get_object_or_404(Project, pk=pk, owner=request.user)

    if project.status == Project.STATUS_OPEN:
        project.status = Project.STATUS_CLOSED
        project.save()

    return JsonResponse({'status': 'ok', 'project_status': project.status})
