from django.db import models
from tinymce.models import HTMLField
# ----------------------------
# STATE MODEL
# ----------------------------
class State(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True, blank=True)

    def __str__(self):
        return self.name


# ----------------------------
# CITY MODEL
# ----------------------------
class City(models.Model):
    state = models.ForeignKey(State, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    slug = models.SlugField(blank=True)
    highlight = models.BooleanField(default=False)
    scraped = models.BooleanField(default=False)  # 🔥 ADD THIS

    heading = models.CharField(max_length=255, blank=True,null=True)
    meta_title = models.CharField(max_length=255, blank=True,null=True)
    meta_description = models.TextField(blank=True, null=True)
    meta_keyword = models.TextField(blank=True, null=True)
    description = HTMLField(blank=True,null=True)
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=4.5)
    review_count = models.IntegerField(default=746)
    date=models.DateField(auto_now=True,null=True,blank=True)
    


    def __str__(self):
        return f"{self.name}"

    class Meta:
        unique_together = ('state', 'slug')


# ----------------------------
# SERVICE CATEGORY MODEL
# ----------------------------



# ----------------------------
# CONTRACTOR MODEL
# ----------------------------
class Contractor(models.Model):
    image1 = models.URLField(max_length=1024, blank=True, null=True)
    image2 = models.URLField(max_length=1024, blank=True, null=True)
    image3 = models.URLField(max_length=1024, blank=True, null=True)
    image4 = models.URLField(max_length=1024, blank=True, null=True)
    image5 = models.URLField(max_length=1024, blank=True, null=True)
    
    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=15)
    email = models.EmailField(blank=True, null=True)
    password = models.CharField(max_length=40,blank=True, null=True)

    city = models.ForeignKey(City, on_delete=models.CASCADE)


    address = models.TextField(null=True,blank=True)

    aboutus = HTMLField(default="",null=True, blank=True)
    

    verified = models.BooleanField(default=False)
    featured = models.BooleanField(default=False)


    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


# ----------------------------
# LEAD MODEL
# ----------------------------
class Lead(models.Model):
    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=15)
    city = models.ForeignKey(City, on_delete=models.SET_NULL, null=True)
    message = models.TextField(blank=True)
    assigned_to = models.ForeignKey(
        Contractor,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    status=models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} - {self.phone}"



# ----------------------------
# BLOG CATEGORY MODEL
# ----------------------------
class BlogCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True, blank=True)

    def __str__(self):
        return self.name

# ----------------------------
# BLOG MODEL
# ----------------------------
class Blog(models.Model):
    category = models.ForeignKey(BlogCategory, on_delete=models.CASCADE,null=True, blank=True)
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255,unique=True, blank=True)
    image = models.URLField(max_length=1024, blank=True, null=True)
    heading = models.CharField(max_length=255, blank=True,null=True)
    meta_description = models.TextField(blank=True, null=True)
    meta_keyword = models.TextField(blank=True, null=True)
    description = HTMLField(blank=True,null=True)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateField(auto_now=True)
    status=models.BooleanField(default=False)
    employee=models.CharField(max_length=255, blank=True,null=True)

    def __str__(self):
        return self.title



# ----------------------------
# CONTACT US MODEL
# ----------------------------
class Contact(models.Model):
    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=255, blank=True,null=True)
    subject = models.CharField(max_length=200,blank=True, null=True)
    message = models.TextField(blank=True, null=True)
    date=models.DateTimeField(auto_now_add=True)
    status =models.BooleanField(default=False)

    def __str__(self):
        return self.name


