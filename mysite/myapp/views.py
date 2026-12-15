from django.shortcuts import get_object_or_404, redirect, render
from .models import ChatRoom


def index(request):
    chatrooms = ChatRoom.objects.all()
    return render(request, 'myapp/index.html', {'chatrooms': chatrooms})


def join(request, slug):
    chatroom = get_object_or_404(ChatRoom, slug=slug)

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        if username:
            request.session['username'] = username
            request.session['room_slug'] = slug
            return redirect('room', slug=slug)

    return render(request, 'myapp/join.html', {'chatroom': chatroom})


def room(request, slug):
    chatroom = get_object_or_404(ChatRoom, slug=slug)

    # If no username in session, send them to the join page
    username = request.session.get('username')
    if not username:
        return redirect('join', slug=slug)

    if request.method == 'POST':
        content = request.POST.get('message', '').strip()
        if content:
            sender = request.user if request.user.is_authenticated else None
            chatroom.messages.create(sender=sender, content=content)

    return render(request, 'myapp/room.html', {
        'chatroom': chatroom,
        'messages': chatroom.messages.select_related('sender').all(),
        'username': username,
    })
