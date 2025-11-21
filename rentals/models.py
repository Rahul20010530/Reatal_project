from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
import math

User = get_user_model()

class Book(models.Model):
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255, blank=True, null=True)
    page_count = models.IntegerField(default=100)
    openlibrary_key = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return self.title


class Rental(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    book = models.ForeignKey(Book, on_delete=models.CASCADE)

    start_date = models.DateField(default=timezone.now)
    end_date = models.DateField()
    returned_at = models.DateField(null=True, blank=True)

    total_fee = models.FloatField(default=0)

    FREE_MONTHS = 1

    @property
    def is_active(self):
        return self.returned_at is None

    def months_between(self, start, end):
        days = (end - start).days
        if days <= 0:
            return 0
        return math.ceil(days / 30)

    def compute_fee_until(self, new_end_date):
        total_months = self.months_between(self.start_date, new_end_date)
        billable = max(0, total_months - self.FREE_MONTHS)
        return billable * (self.book.page_count / 100)

    def extend(self, months=1):
        from datetime import timedelta
        old_end = self.end_date
        new_end = old_end + timedelta(days=30 * months)
        self.total_fee = self.compute_fee_until(new_end)
        self.end_date = new_end
        self.save()
        return self
