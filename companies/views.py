from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import tpo_required

from .forms import CompanyForm
from .models import Company


@tpo_required
def company_list(request):
    companies = Company.objects.all()
    q = request.GET.get('q', '').strip()
    if q:
        companies = companies.filter(name__icontains=q)

    paginator = Paginator(companies, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    params = request.GET.copy()
    params.pop('page', None)
    return render(request, 'companies/company_list.html', {
        'page_obj': page_obj, 'q': q, 'total': paginator.count, 'qs': params.urlencode()})


@tpo_required
def company_add(request):
    form = CompanyForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        company = form.save()
        messages.success(request, f'{company.name} added.')
        return redirect('companies:detail', pk=company.pk)
    return render(request, 'companies/company_form.html', {'form': form, 'title': 'Add company'})


@tpo_required
def company_detail(request, pk):
    company = get_object_or_404(Company, pk=pk)
    drives = company.drives.all()
    return render(request, 'companies/company_detail.html', {'company': company, 'drives': drives})


@tpo_required
def company_edit(request, pk):
    company = get_object_or_404(Company, pk=pk)
    form = CompanyForm(request.POST or None, instance=company)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Company updated.')
        return redirect('companies:detail', pk=company.pk)
    return render(request, 'companies/company_form.html', {'form': form, 'title': 'Edit company'})


@tpo_required
def company_delete(request, pk):
    company = get_object_or_404(Company, pk=pk)
    if request.method == 'POST':
        try:
            company.delete()
        except ProtectedError:
            messages.error(request, 'This company has placement drives and cannot be deleted.')
            return redirect('companies:detail', pk=company.pk)
        messages.success(request, 'Company deleted.')
        return redirect('companies:list')
    return render(request, 'companies/company_confirm_delete.html', {'company': company})
