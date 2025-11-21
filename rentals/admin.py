from django.contrib import admin
from django.urls import path
from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from .models import Book, Rental
from .forms import StartRentalForm, ExtendRentalForm
from .services import fetch_book_from_openlibrary


class IsActiveFilter(admin.SimpleListFilter):
    title = "Rental Status"
    parameter_name = "is_active"

    def lookups(self, request, model_admin):
        return [
            ("active", "Active"),
            ("returned", "Returned"),
        ]

    def queryset(self, request, queryset):
        if self.value() == "active":
            return queryset.filter(returned_at__isnull=True)
        if self.value() == "returned":
            return queryset.filter(returned_at__isnull=False)
        return queryset


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "page_count")
    search_fields = ("title", "author")

    change_form_template = "admin/rentals/book_form.html"

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path("fetch-book/", self.admin_site.admin_view(self.fetch_book_api), name="fetch_book_api"),
        ]
        return custom_urls + urls

    def fetch_book_api(self, request):
        title = request.GET.get("title")
        data = fetch_book_from_openlibrary(title)
        return JsonResponse(data or {})


@admin.register(Rental)
class RentalAdmin(admin.ModelAdmin):
    list_display = ("user", "book", "start_date", "end_date", "total_fee", "is_active")
    list_filter = (IsActiveFilter, "start_date")
    search_fields = ("user__username", "book__title")

    actions = ["extend_one_month"]

    # Bulk action
    def extend_one_month(self, request, queryset):
        updated = 0
        for rental in queryset:
            rental.extend(months=1)
            updated += 1
        self.message_user(request, f"Extended {updated} rentals by 1 month.")
    extend_one_month.short_description = "Extend selected rentals by 1 month"

    # Custom URLs
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path("start-rental/", self.admin_site.admin_view(self.start_rental_view),
                 name="rentals_start_rental"),
            path("<int:rental_id>/extend/", self.admin_site.admin_view(self.extend_rental_view),
                 name="rentals_extend_rental"),
        ]
        return custom_urls + urls

    # START RENTAL PAGE
    def start_rental_view(self, request):
        if request.method == "POST":
            form = StartRentalForm(request.POST)
            if form.is_valid():
                rental = form.save()
                messages.success(request, f"Rental started for {rental.user} - {rental.book}")
                return redirect("admin:rentals_rental_change", rental.pk)
        else:
            form = StartRentalForm()

        context = dict(
            self.admin_site.each_context(request),
            form=form,
            title="Start new rental",
        )
        return render(request, "admin/rentals/start_rental.html", context)

    # EXTEND RENTAL PAGE
    def extend_rental_view(self, request, rental_id):
        rental = self.get_object(request, rental_id)
        if not rental:
            messages.error(request, "Rental not found.")
            return redirect("admin:rentals_rental_changelist")

        if request.method == "POST":
            form = ExtendRentalForm(request.POST)
            if form.is_valid():
                form.extend(rental)
                messages.success(request, "Rental extended successfully.")
                return redirect("admin:rentals_rental_change", rental.pk)
        else:
            form = ExtendRentalForm()

        context = dict(
            self.admin_site.each_context(request),
            form=form,
            title=f"Extend rental for {rental}",
            rental=rental,
        )
        return render(request, "admin/rentals/extend_rental.html", context)
