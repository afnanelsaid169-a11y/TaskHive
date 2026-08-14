from groq import Groq
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from.models import Task, Bid
from.forms import TaskForm, BidForm

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'tasks/registration/register.html', {'form': form})

def home(request):
    tasks = Task.objects.filter(status='Open').order_by('-created_at')
    return render(request, 'tasks/home.html', {'tasks': tasks})

@login_required
def task_create(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.created_by = request.user
            task.save()

            try:
                # المفتاح بتاعي هحطه هنا 
                client = Groq(
                    api_key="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 .GROQ_API_KEY",
                )

                prompt = f"What are the top 2 risks for this project? Title: {task.title}, Description: {task.description}, Category: {task.category}"

                response = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[
                        {"role": "user", "content": prompt},
                    ]
                )
                task.risk_assessment = response.choices[0].message.content
                task.save()

            except Exception as e:
                task.risk_assessment = f"AI Error: {e}"
                task.save()

            return redirect('task_detail', pk=task.pk)
    else:
        form = TaskForm()
    return render(request, 'tasks/task_form.html', {'form': form})

def task_detail(request, pk):
    task = get_object_or_404(Task, pk=pk)
    bids = task.bids.all()
    bid_form = BidForm()

    if request.method == 'POST' and request.user!= task.created_by:
        bid_form = BidForm(request.POST)
        if bid_form.is_valid():
            bid = bid_form.save(commit=False)
            bid.task = task
            bid.freelancer = request.user
            bid.save()
            return redirect('task_detail', pk=task.pk)

    return render(request, "tasks/task_detail.html", {'task': task, 'bids': bids, 'bid_form': bid_form})

@login_required
def choose_bid(request, task_pk, bid_pk):
    task = get_object_or_404(Task, pk=task_pk)
    bid = get_object_or_404(Bid, pk=bid_pk)
    if request.user == task.created_by:
        task.status = 'Assigned'
        task.save()
    return redirect('task_detail', pk=task.pk)

@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if task.created_by == request.user:
        task.delete()
    return redirect('home')