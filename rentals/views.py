from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model

User = get_user_model()

@login_required
def student_dashboard(request, user_id=None):
    if user_id:
        student = get_object_or_404(User, id=user_id)
    else:
        student = request.user

    rentals = student.rental_set.select_related("book").all()
    total_fees = sum(r.total_fee for r in rentals)

    return render(
        request,
        "rentals/student_dashboard.html",
        {
            "student": student,
            "rentals": rentals,
            "total_fees": total_fees,
        }
    )
