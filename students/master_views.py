import csv

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Exists, OuterRef, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import tpo_required

from .master_forms import MasterStudentForm, MasterUploadForm
from .master_import import import_master_csv
from .models import Branch, MasterStudent, StudentProfile


@tpo_required
def master_list(request):
    registered = StudentProfile.objects.filter(enrollment_no=OuterRef('enrollment_no'))
    students = (MasterStudent.objects.select_related('branch')
                .annotate(is_registered=Exists(registered)))

    q = request.GET.get('q', '').strip()
    branch = request.GET.get('branch', '')
    year = request.GET.get('year', '')
    status = request.GET.get('status', '')

    if q:
        students = students.filter(Q(name__icontains=q) | Q(enrollment_no__icontains=q))
    if branch.isdigit():
        students = students.filter(branch_id=branch)
    if year.isdigit():
        students = students.filter(graduation_year=year)
    if status == 'registered':
        students = students.filter(is_registered=True)
    elif status == 'not_registered':
        students = students.filter(is_registered=False)

    paginator = Paginator(students, 25)
    page_obj = paginator.get_page(request.GET.get('page'))

    params = request.GET.copy()
    params.pop('page', None)

    return render(request, 'students/master_list.html', {
        'page_obj': page_obj,
        'total': paginator.count,
        'branches': Branch.objects.all(),
        'years': (MasterStudent.objects.order_by('graduation_year')
                  .values_list('graduation_year', flat=True).distinct()),
        'q': q, 'branch': branch, 'year': year, 'status': status,
        'qs': params.urlencode(),
    })


@tpo_required
def master_add(request):
    form = MasterStudentForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Student added to the master list.')
        return redirect('masterlist:list')
    return render(request, 'students/master_form.html', {'form': form, 'title': 'Add student'})


@tpo_required
def master_edit(request, pk):
    entry = get_object_or_404(MasterStudent, pk=pk)
    form = MasterStudentForm(request.POST or None, instance=entry)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Master list entry updated.')
        return redirect('masterlist:list')
    return render(request, 'students/master_form.html', {'form': form, 'title': 'Edit student'})


@tpo_required
def master_delete(request, pk):
    entry = get_object_or_404(MasterStudent, pk=pk)
    is_registered = StudentProfile.objects.filter(enrollment_no=entry.enrollment_no).exists()
    if request.method == 'POST':
        if is_registered:
            messages.error(request, 'This student has already registered, so the entry cannot be deleted.')
        else:
            entry.delete()
            messages.success(request, 'Entry deleted from the master list.')
        return redirect('masterlist:list')
    return render(request, 'students/master_confirm_delete.html',
                  {'entry': entry, 'is_registered': is_registered})


@tpo_required
def master_upload(request):
    errors = []
    form = MasterUploadForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        added, updated, errors = import_master_csv(form.cleaned_data['file'])
        if not errors:
            messages.success(request, f'Upload complete: {added} added, {updated} updated.')
            return redirect('masterlist:list')
    return render(request, 'students/master_upload.html', {
        'form': form, 'errors': errors[:20], 'error_count': len(errors)})


@tpo_required
def master_sample_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="master_list_sample.csv"'
    writer = csv.writer(response)
    writer.writerow(['enrollment_no', 'name', 'branch', 'graduation_year'])
    writer.writerow(['ACE2302', 'Rahul Sharma', 'CSE', 2027])
    writer.writerow(['ACE2303', 'Priya Verma', 'IT', 2027])
    return response