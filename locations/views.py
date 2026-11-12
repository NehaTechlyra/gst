from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from company.models import Company
from .forms import LocationForm
from company_settings.models import Location
from Lyraerp.utils.redirect_utils import redirect_with_company


def _company_for_request(request):
    company_id = getattr(request, "company_id", None)
    return Company.objects.filter(pk=company_id).first() if company_id else None


@login_required
def location_list(request):
    if not getattr(request, "is_company_owner", False):
        return HttpResponseForbidden("Only the company owner can manage locations.")
    return render(request, "locations/location_list.html", {
        "locations": Location.objects.filter(company_id=request.company_id),
        "form": LocationForm(),
    })


@login_required
def location_add(request):
    if not getattr(request, "is_company_owner", False):
        return HttpResponseForbidden("Only the company owner can manage locations.")
    company = _company_for_request(request)
    if not company:
        return HttpResponseForbidden("Company context is missing.")
    form = LocationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        location = form.save(commit=False)
        location.company = company
        location.created_by = request.user
        location.save()
        messages.success(request, "Location created.")
        return redirect_with_company(request, "location_list")
    return render(request, "locations/location_list.html", {
        "locations": Location.objects.filter(company_id=request.company_id), "form": form,
    })


@login_required
def location_edit(request, pk):
    if not getattr(request, "is_company_owner", False):
        return HttpResponseForbidden("Only the company owner can manage locations.")
    location = get_object_or_404(Location, pk=pk, company_id=request.company_id)
    form = LocationForm(request.POST or None, instance=location)
    if request.method == "POST" and form.is_valid():
        location = form.save(commit=False)
        location.updated_by = request.user
        location.save()
        messages.success(request, "Location updated.")
        return redirect_with_company(request, "location_list")
    return render(request, "locations/location_list.html", {
        "locations": Location.objects.filter(company_id=request.company_id), "form": form, "editing": location,
    })
