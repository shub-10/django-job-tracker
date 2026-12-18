from rest_framework import serializers
from .models import Application, JobPost



class JobPostSerializer(serializers.ModelSerializer):
   class Meta:
      model = JobPost
      fields = ['id', 'title', 'company', 'experience', 'description', 'location', 'posted_by']


class ApplicationSerializer(serializers.ModelSerializer):
   class Meta:
      model = Application
      fields = ['id', 'job_post', 'user', 'status', 'phone', 'resume']

   def validate_phone(self, value):
      if not value or not value.isdigit() or len(value) != 10:
         raise serializers.ValidationError("Invalid phone number")
      return value

   def validate_resume(self, file):
      if file is None:
         raise serializers.ValidationError("Resume is required")
      if file.content_type != "application/pdf" or not file.name.endswith(".pdf"):
         raise serializers.ValidationError("Invalid resume file")
      if file.size > 10 * 1024 * 1024:
         raise serializers.ValidationError("Resume file is too large")
      return file

  