from django import forms
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta

from .models import Book, Rental
from .services import fetch_book_from_openlibrary

User = get_user_model()


class StartRentalForm(forms.Form):
    user = forms.ModelChoiceField(queryset=User.objects.all())
    book_title = forms.CharField(max_length=255)

    def save(self):
        title = self.cleaned_data["book_title"]
        user = self.cleaned_data["user"]

        data = fetch_book_from_openlibrary(title)

        if data:
            book, _ = Book.objects.get_or_create(
                title=data["title"],
                defaults={
                    "author": data["author"],
                    "page_count": data["page_count"],
                    "openlibrary_key": data["openlibrary_key"],
                }
            )
        else:
            book = Book.objects.create(
                title=title,
                author="Unknown",
                page_count=100
            )

        start = timezone.now().date()
        end = start + timedelta(days=30)

        return Rental.objects.create(
            user=user,
            book=book,
            start_date=start,
            end_date=end,
            total_fee=0
        )


class ExtendRentalForm(forms.Form):
    months = forms.IntegerField(min_value=1, initial=1)

    def extend(self, rental):
        return rental.extend(self.cleaned_data["months"])
