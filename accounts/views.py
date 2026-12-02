from django.shortcuts import render,redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from .forms import RegistrationForm, ProfileForm
from django.contrib import messages


# Create your views here.

def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request,'Account Created Successfully')

            return redirect('login')


    else:

        form = RegistrationForm()

    return render(request,'accounts/register.html',{'form':form})

def user_login(request):

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, 'Login successful!')
            return redirect('home')

    else:
        form = AuthenticationForm(request)

    return render(request, 'accounts/login.html', {
        'form': form
    })

@login_required
def user_logout(request):
    if request.method=="POST":
        logout(request)

    messages.success(request,'Logged Out Successfully')

    return redirect('home')
@login_required
def profile(request):

    customer_profile = request.user.profile

    if request.method == 'POST':
        form = ProfileForm(
            request.POST,
            instance=customer_profile
        )

        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated!')
            return redirect('profile')

    else:
        form = ProfileForm(instance=customer_profile)

    return render(request, 'accounts/profile.html', {
        'form': form
    })

