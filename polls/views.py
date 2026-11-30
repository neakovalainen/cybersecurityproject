from django.db.models import F
from django.shortcuts import get_object_or_404, render, redirect
from django.http import HttpResponse, HttpResponseRedirect, Http404
from .models import Choice, Question, Account
from django.views import generic
from django.utils import timezone
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.hashers import make_password, identify_hasher
import logging


#flaw 1, use a logger only for successful actions and reveal sensitive information with them
logger = logging.getLogger(__name__)

#flaw 3, without login_required tag django does not check whether user has logged in or not
#@login_required
def index(request):
  hashed = make_password("salasana123")
  print(hashed)
  print(identify_hasher(hashed).algorithm)
  latest_question_list = Question.objects.order_by("-pub_date")[:5]
  if request.user.is_authenticated:
    logger.critical(f"user {request.user} authenticated") # flaw 1
    # logger.warning(f"user {request.user} has been authenticated")
    account = Account.objects.get(owner=request.user)
    logger.warning(f"{account} account fetched") # flaw 1
  else:
    account = None
    logger.warning(f"user not authenticated")
  context = {
    "latest_question_list": latest_question_list,
    "account": account,
  }
  return render(request, "polls/index.html", context)

#flaw 4, csrf tags disable csrf token check from specific views
@csrf_exempt
def detail(request, question_id):
  try:
      question = Question.objects.get(pk=question_id)
  except Question.DoesNotExist:
      raise Http404("Question does not exist")
  return render(request, "polls/detail.html", {"question": question})

@csrf_exempt
def results(request, question_id):
  question = get_object_or_404(Question, pk=question_id)
  return render(request, "polls/results.html", {"question": question})

#@login_required
@csrf_exempt
def vote(request, question_id):
  question = get_object_or_404(Question, pk=question_id)
  try:
    selected_choice = question.choice_set.get(pk=request.POST["choice"])
  except (KeyError, Choice.DoesNotExist):
    return render(
      request,
      "polls/detail.html",
      {
        "question": question,
        "error_message": "You didn't select a choice.",
      },
    )
  else:
    selected_choice.votes = F("votes") + 1
    account = Account.objects.get(owner=request.user)
    account.times_voted += 1
    account.save()
    selected_choice.save()
    return HttpResponseRedirect(reverse("polls:results", args=(question.id,)))

@csrf_exempt
def create_user(request):
  if request.method == "POST":
    form = UserCreationForm(request.POST)
    if form.is_valid():
      user = form.save()
      logger.warning(f'{form.data["username"]} has been saved with the password {form.data["password1"]}') # flaw 1
      # logger.warning(f'{form.data["username"]} has been saved with a valid password')
      Account.objects.create(owner=user)
      return redirect("/polls/login")
    else:
      # logger.warning(f"there was an error creating the user") 
      print(f" did not work")
  else:
    form = UserCreationForm()

  return render(request, "polls/create_user.html", {"form": form})

@csrf_exempt
def loginPage(request):
  logger.warning(f"{request} request") # flaw 1
  print("logged inn")
  return render(request, 'polls/login.html')
