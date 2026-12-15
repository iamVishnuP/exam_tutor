
from django.shortcuts import render, get_object_or_404

from accounts.serializers import TutorSerializer,TutorProfileSerializer, StudentSerializer,StudentProfileSerializer
from accounts.models import TutorProfile,StudentProfile

from rest_framework.generics import CreateAPIView,UpdateAPIView,RetrieveAPIView,DestroyAPIView
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import authentication,permissions

from accounts.permissions import IsTutor

# Create your views here.

class TutorSignUpView(CreateAPIView):

    serializer_class=TutorSerializer


class TutorRetreieveUpdateView(APIView):

    authentication_classes=[authentication.TokenAuthentication]
    permission_classes=[IsTutor]

    def get(self,request):

        auth_user=request.user
        qs=TutorProfile.objects.get(user=auth_user)
        serializer_instance= TutorProfileSerializer(qs)
        return Response(serializer_instance.data)

    def put(self,request):
        auth_user=request.user
        instance=TutorProfile.objects.get(user=auth_user)
        form_data=request.data
        serializer_instance=TutorProfileSerializer(data=form_data,instance=instance)
        if serializer_instance.is_valid():
            serializer_instance.save()
            return Response(serializer_instance.data)
        else:
            return Response(serializer_instance.errors)


class StudentSignUpView(CreateAPIView):

    serializer_class = StudentSerializer

class StudentRetreiveUpdateView(UpdateAPIView, RetrieveAPIView):

    serializer_class = StudentProfileSerializer

    authentication_classes = [authentication.TokenAuthentication]

    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):

        return get_object_or_404(
            StudentProfile,
            user=self.request.user
        )


