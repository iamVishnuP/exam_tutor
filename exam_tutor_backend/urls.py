"""
URL configuration for exam_tutor_backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from rest_framework.authtoken.views import ObtainAuthToken
from accounts.views import TutorSignUpView,TutorRetreieveUpdateView, StudentSignUpView,StudentRetreiveUpdateView
from assesment_management.views import AssesmentListCreateView,AssesmentRetreiveUpdateDeleteView
from question_management.views import QuestionCreateView,QuestionRetreiveUpdateDeleteView
from submission_management.views import SubmissionListView, SubmissionCreateView,SubmissionRetrieveView,SubmissionSubmitView
from answer_management.views import AnswerListView,AnswerRetrieveUpdateView,AnswerCreateView
from evaluation_management.views import EvaluationCreateView,EvaluationRetrieveUpdateView
from result_management.views import ResultCreateView,ResultRetrieveView,ResultListView,ResultPublishView
from ai_evaluation.views import AIEvaluationCreateView

urlpatterns = [
    path('admin/', admin.site.urls),

    # register accounts

    #tutor
    path('tutor/signup/', TutorSignUpView.as_view()),
    path('tutor/profile/', TutorRetreieveUpdateView.as_view()),

    #student
    path('student/signup/', StudentSignUpView.as_view()),
    path('student/profile/', StudentRetreiveUpdateView.as_view()),


    # token
    path('token/', ObtainAuthToken.as_view()),

    #assesment
     path('tutor/assesments/',AssesmentListCreateView.as_view()),

     path('tutor/assesments/<int:pk>/',AssesmentRetreiveUpdateDeleteView.as_view()),

     #questions
    path('assessment/<int:pk>/questions/', QuestionCreateView.as_view()),
    path('questions/<int:pk>/',QuestionRetreiveUpdateDeleteView.as_view()),


    # submissions

    path('student/submissions/',SubmissionListView.as_view()),
    path('student/submissions/<int:pk>/',SubmissionRetrieveView.as_view()),
    path('student/assessments/<int:pk>/submission/',SubmissionCreateView.as_view()),
    path("student/submissions/<int:pk>/submit/",SubmissionSubmitView.as_view()),

    #answer
    path("student/submissions/<int:pk>/answers/",AnswerListView.as_view()),
    path("student/submissions/<int:submission_id>/questions/<int:question_id>/answer/",AnswerCreateView.as_view()),
    path("student/submissions/<int:submission_id>/answers/<int:pk>/",AnswerRetrieveUpdateView.as_view()),


    # evaluation

     path("answers/<int:pk>/evaluations/",EvaluationCreateView.as_view()),
     path("answers/<int:pk>/ai-evaluation/",AIEvaluationCreateView.as_view()),
     path("evaluations/<int:pk>/",EvaluationRetrieveUpdateView.as_view()),

     #result

    path('submission/<int:pk>/results/',ResultCreateView.as_view()),
    path('results/',ResultListView.as_view()),
    path('result/<int:pk>/',ResultRetrieveView.as_view()),
    path('results/<int:pk>/publish/',ResultPublishView.as_view()),
    
    


]
