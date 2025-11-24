from django.shortcuts import render
from django.contrib.auth.decorators import login_required
# Create your views here.
@login_required
def postreport(request, post_id):
    return None
    if request.method == 'POST':
        report_reason = request.POST.get('report_reason')
        # Here you would typically save the report to the database
        # For example:
        # Report.objects.create(user=request.user, post_id=post_id, reason=report_reason)
        return render(request, 'report_app/report_success.html', {'post_id': post_id})
    else:
        return render(request, 'report_app/report_form.html', {'post_id': post_id})