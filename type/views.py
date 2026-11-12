from django.shortcuts import render, redirect, get_object_or_404
from Lyraerp.utils.redirect_utils import redirect_with_company
from django.contrib.auth.decorators import login_required
from .models import Type
from .forms import TypeForm
from django.core.paginator import Paginator
from django.db.models import Q
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.http import HttpResponse
import csv
from locations.scope import scope_by_creator_location

def type_list(request):
    search_query = request.GET.get('q', '')
    types = scope_by_creator_location(
        Type.objects.filter(status=True).select_related('subcategory', 'subcategory__category'),
        request,
    )

    if search_query:
        types = types.filter(
            Q(type_name__icontains=search_query) |
            Q(subcategory__subcategory_name__icontains=search_query) |
            Q(subcategory__category__category_name__icontains=search_query)
        )

    types = types.order_by('id')

    if request.GET.get("export") == "csv":
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="types.csv"'
        writer = csv.writer(response)
        writer.writerow(["Type Name", "Subcategory", "Category"])
        for t in types:
            writer.writerow([
                t.type_name or "",
                t.subcategory.subcategory_name if t.subcategory else "",
                t.subcategory.category.category_name if t.subcategory and t.subcategory.category else "",
            ])
        return response

    paginator = Paginator(types, 10)
    page_number = request.GET.get('page')
    type_page = paginator.get_page(page_number)

    return render(request, "type_list.html", {"types": type_page, "search_query": search_query})



@login_required
def add_type(request):
    if request.method == "POST":
        form = TypeForm(request.POST)
        form.fields['subcategory'].queryset = scope_by_creator_location(
            form.fields['subcategory'].queryset, request
        )
        if form.is_valid():
            obj = form.save(commit=False)
            obj.created_by = request.user
            obj.save()
            messages.success(request, "Type added successfully.")
            return redirect_with_company('type_list')
    else:
        form = TypeForm()
        form.fields['subcategory'].queryset = scope_by_creator_location(
            form.fields['subcategory'].queryset, request
        )

    return render(request, 'add_type.html', {'form': form, 'title': 'Add New Type'})


@login_required
def edit_type(request, pk):
    obj = get_object_or_404(scope_by_creator_location(Type.objects.all(), request), pk=pk)

    if request.method == "POST":
        form = TypeForm(request.POST, instance=obj)
        form.fields['subcategory'].queryset = scope_by_creator_location(
            form.fields['subcategory'].queryset, request
        )
        if form.is_valid():
            obj = form.save(commit=False)
            if not obj.created_by:
                obj.created_by = request.user
            obj.updated_by = request.user
            obj.save()
            messages.success(request, "Type edited successfully.")
            return redirect_with_company('type_list')
    else:
        form = TypeForm(instance=obj)
        form.fields['subcategory'].queryset = scope_by_creator_location(
            form.fields['subcategory'].queryset, request
        )

    return render(request, 'add_type.html', {'form': form, 'title': 'Edit Type'})


@require_POST
def delete_type(request, pk):
    obj = get_object_or_404(scope_by_creator_location(Type.objects.all(), request), pk=pk)
    obj.status = False
    obj.save(update_fields=["status"])
    messages.success(request, "Type deleted successfully.")
    return redirect_with_company('type_list')
