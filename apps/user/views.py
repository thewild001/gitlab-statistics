from django.shortcuts import render, redirect
from django.contrib import auth, messages

from apps.user.models import User, UserProfile




def login_user(request):
    username = request.POST['username']
    password = request.POST['password']

    user = auth.authenticate(username=username, password=password)

    if user is not None and user.is_active:
        # Correct password, and the user is marked "active"
        auth.login(request, user)
        # Redirect to a success page.
        #return HttpResponseRedirect("/account/loggedin/")
        return redirect('gitlab:gitlab_index')
    else:
        # Show an error page
      
        return redirect('user:login')


def logout_user(request):

    auth.logout(request)
    # Redirect to a success page.
    return redirect('user:login')



def register_user(request):

    parameters = request.POST

    first_name = parameters['firstname']
    last_name = parameters['lastname']
    email = parameters['email']

    username = parameters['username']
    password = parameters['password']
    rpassword = parameters['rpassword']

    tnc = parameters['tnc']

    user_obj = User.objects.create(first_name=first_name,
                                  last_name=last_name,
                                  username=username,
                                  email=email,
                                  password=password
                                  )
    user_obj.set_password(password)
    user_obj.save()

    #profile = UserProfile.objects.filter(pk=user_obj.pk, user=user_obj).first()
    #profile.fullname = first_name +' '+ last_name
    #profile.save()
    

    # autenticate user post register
    user = auth.authenticate(username=username, password=password)

    if user is not None and user.is_active:
        # Correct password, and the user is marked "active"
        auth.login(request, user)
        # Redirect to a success page.
        messages.success(request, 'Your has been registered successfull!!!.')
        return redirect('gitlab:gitlab_index')
    else:
        # Show an error page
      
        return redirect('user:login')


