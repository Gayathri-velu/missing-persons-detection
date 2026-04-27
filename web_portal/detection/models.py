from django.db import models

class MissingPerson(models.Model):
    name = models.CharField(max_length=100)
    age = models.IntegerField()
    gender = models.CharField(max_length=10)
    location = models.CharField(max_length=200)
    date_reported = models.DateField(auto_now_add=True)
    photo = models.ImageField(upload_to='missing_persons/')
    description = models.TextField(blank=True)
    is_found = models.BooleanField(default=False)
    contact_number = models.CharField(max_length=15, blank=True)

    class Meta:
        # Prevent duplicate registration
        unique_together = ['name', 'age', 'gender']

    def __str__(self):
        return f"{self.name} ({'Found' if self.is_found else 'Missing'})"
    
    from django.db import models

class MissingPerson(models.Model):
    name = models.CharField(max_length=100)
    age = models.IntegerField()
    gender = models.CharField(max_length=10)
    location = models.CharField(max_length=200)
    date_reported = models.DateField(auto_now_add=True)
    photo = models.ImageField(upload_to='missing_persons/')
    description = models.TextField(blank=True)
    is_found = models.BooleanField(default=False)
    contact_number = models.CharField(max_length=15, blank=True)
    email = models.EmailField(blank=True)  # ← new field

    class Meta:
        unique_together = ['name', 'age', 'gender']

    def __str__(self):
        return f"{self.name} ({'Found' if self.is_found else 'Missing'})"
    