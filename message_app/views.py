from django.shortcuts import render, redirect
from auth_app.models import User
from .models import Message
from .forms import MessageForm
from django.contrib.auth.decorators import login_required
from django.db.models import Q,Max
# Create your views here.
@login_required
def message(request):
    # Get the current user
    current_user = request.user
    participants = User.objects.exclude(id=current_user.id).annotate(
        last_message_time=Max(
            'senderid_n__messagetime',
            filter=Q(senderid_n__receiver=current_user) | Q(receiverid_n__sender=current_user)
        )
    ).order_by('last_message_time')
    return render(request, 'message_app/message.html', {'participants': participants})
@login_required
def chat(request, user_id):
    current_user = request.user
    other_user = User.objects.get(id=user_id)
    participants = User.objects.exclude(id=current_user.id).annotate(
        last_message_time=Max(
            'senderid_n__messagetime',
            filter=Q(senderid_n__receiver=current_user) | Q(receiverid_n__sender=current_user)
        )
    ).order_by('last_message_time')
    messages = Message.objects.filter(
        Q(sender=current_user, receiver=other_user) | Q(sender=other_user, receiver=current_user)
    ).order_by('messagetime')
    if request.method == 'POST':
        form = MessageForm(request.POST, request.FILES)
        if form.is_valid():
            message = form.save(commit=False)
            message.sender = current_user
            message.receiver = other_user
            message.save()
            return redirect('message_app:chat', user_id=user_id)
    else:
        form = MessageForm()
    return render(request, 'message_app/chat.html', {
        'messages': messages, 
        'other_user': other_user,
        'participants': participants,
        'form': form,
    })

    