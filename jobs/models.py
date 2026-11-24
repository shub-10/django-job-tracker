from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
  class Role(models.TextChoices):
    CANDIDATE = "candidate", "Candidate"
    RECRUITER = "recruiter", "Recruiter"

  email = models.EmailField(unique=True)
  role = models.CharField(max_length=20 , choices=Role.choices)

  USERNAME_FIELD = "email"
  REQUIRED_FIELDS = ["username"]

class JobPost(models.Model):
    class Location(models.TextChoices):
      INDORE = "indore", "Indore"
      BANGALORE = "bangalore", "Bangalore"
      MUMBAI = "mumbai", "Mumbai"
      PUNE = "pune", "Pune"
      CHENNAI = "chennai", "Chennai"
      HYDERABAD = "hyderabad", "Hyderabad"
      KOLKATA = "kolkata", "Kolkata"
      DELHI = "delhi", "Delhi"
      CHANDIGARH = "chandigarh", "Chandigarh"
      JAIPUR = "jaipur", "Jaipur"
      LUCKNOW = "lucknow", "Lucknow"
      AHMEDABAD = "ahmedabad", "Ahmedabad"
      SURAT = "surat", "Surat"
      NAGPUR = "nagpur", "Nagpur"
      GURGAON = "gurgaon", "Gurgaon"
      NOIDA = "noida", "Noida"
    class Meta:
      constraints = [
        models.UniqueConstraint(
          fields=["posted_by", "title", "company", "location", "experience"],
          name="unique_job_post_per_company_location",  
        )
      ]
    title = models.CharField(max_length=200)
    company = models.CharField(max_length=200)
    experience = models.IntegerField()
    description = models.TextField()
    location = models.CharField(max_length=20, choices=Location.choices, default=Location.INDORE)
    posted_by = models.ForeignKey(User, on_delete=models.CASCADE)


    def __str__(self) -> str:
        return f"{self.title} at {self.company}"


class Application(models.Model):
  class Status(models.TextChoices):
    PENDING = "pending", "Pending"
    APPROVED = "approved", "Approved"
    REJECTED = "rejected", "Rejected"
    HIRED = "hired", "Hired"
    
  class Meta:
    constraints = [
      models.UniqueConstraint(
        fields=["job_post", "user"],
        name="unique_application_per_job_user",
      )
    ]
  job_post = models.ForeignKey(JobPost, on_delete=models.CASCADE)
  user = models.ForeignKey(User, on_delete=models.CASCADE)
  status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
  phone = models.CharField(max_length=15, null=True)
  resume = models.FileField(upload_to="resumes/", null=True)
  created_at = models.DateTimeField(auto_now_add=True)
  






  

