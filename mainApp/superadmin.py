from django.shortcuts import render, redirect, HttpResponse,get_object_or_404
from django.http import HttpResponseForbidden
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.db.models.functions import TruncDate
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required, user_passes_test
from rest_framework.renderers import JSONRenderer
from django.http import JsonResponse
from rest_framework.parsers import JSONParser
from django.utils.text import slugify
from django.contrib import messages
import requests
import pandas as pd
from django.conf import settings
from django.core.mail import send_mail
from .models import *
import json
import io
from datetime import datetime,timedelta
from django.utils.timezone import now
from django.utils.timezone import make_aware, now
from collections import defaultdict
import xlsxwriter
from io import BytesIO
import request
# For external image upload


# Define the check function for superuser
def is_superuser(user):
    """Ensure the user is a superuser."""
    return user.is_superuser


def dashboard_count(request):
    # Efficiently count objects
    business_count = Contractor.objects.count()
    enquiry_count = Lead.objects.count()
    contact_count = Contact.objects.count()
    return JsonResponse({
        'business_count': business_count,
        'enquiry_count': enquiry_count,
        'contact_count': contact_count,
    })



@login_required(login_url='/login/')
@user_passes_test(is_superuser, login_url='/login/')
def admin_dashboard(request):
    # Efficiently count objects
    business_count = Contractor.objects.count()
    enquiry_count = Lead.objects.count()
    contact_count = Contact.objects.count()
    
    # Fetch data with pagination
    data = Lead.objects.all().order_by('-id')  # Optimize with only('field1', 'field2') if needed
    paginator = Paginator(data, 100)  # Show 100 businesses per page
    page_number = request.GET.get('page')
    page_posts = paginator.get_page(page_number)
    
    # Calculate page range for pagination
    current_page = page_posts.number
    total_pages = paginator.num_pages
    page_range = range(max(current_page - 2, 1), min(current_page + 3, total_pages + 1))
    
    # Render template with context
    return render(request, 'superadmin/index.html', {
        'business_count': business_count,
        'enquiry_count': enquiry_count,
        'contact_count': contact_count,
        'page_posts': page_posts,
        'page_range': page_range,
    })

import requests

def image_store(image_type, image_file):
    BASE_URL = "https://image.spawali.com/add-image/"
    print("Image upload function called...")

    try:
        files = {
            "image": (image_file.name, image_file, image_file.content_type)
        }

        data = {
            "image_type": image_type
        }

        response = requests.post(BASE_URL, data=data, files=files, timeout=15)

        if response.status_code == 201:
            response_data = response.json()
            image_url = response_data.get("file_url")  # ✅ fixed key
            print(f"Image URL retrieved: {image_url}")
            return image_url
        else:
            print("Upload failed:", response.text)
            return None

    except Exception as e:
        print("Error:", e)
        return None


import requests
from io import BytesIO


def download_and_store_image(image_url, image_type):
    try:
        # 1️⃣ Download image from Google Maps
        headers = {
            "User-Agent": "Mozilla/5.0"  # Important for Google-hosted images
        }
        response = requests.get(image_url, headers=headers, timeout=10)

        if response.status_code != 200:
            print("Failed to download image")
            return None

        # 2️⃣ Convert downloaded image to file-like object
        image_bytes = BytesIO(response.content)
        image_bytes.name = "google_map_image.jpg"  # Required for file upload

        # 3️⃣ Upload to your image server
        return image_store_from_url(image_type, image_bytes)

    except Exception as e:
        print("Error:", e)
        return None


def image_store_from_url(image_type, image_file):
    base_url = "https://image.corecuttingindia.com/add-image/"

    files = {
        'image': image_file
    }
    data = {
        'image_type': image_type
    }

    try:
        response = requests.post(base_url, data=data, files=files)

        if response.status_code == 201:
            response_data = response.json()
            return response_data.get("file_url")

        print("Upload failed:", response.text)
        return None

    except Exception as e:
        print("Upload error:", e)
        return None






#Location
@login_required(login_url='/login/')
def state_page(Request):
    if not Request.user.is_superuser:
        return HttpResponseForbidden("You don't have permission to access this page.")
    else:   
       data=State.objects.all().order_by('-id')

       paginator = Paginator(data, 100)  # Show 100 businesses per page
       page_number = Request.GET.get('page')
       page_posts = paginator.get_page(page_number)
       
       # Calculate page range for pagination
       current_page = page_posts.number
       total_pages = paginator.num_pages
       page_range = range(max(current_page - 2, 1), min(current_page + 3, total_pages + 1))
    
    
       return render(Request,'superadmin/state.html',{'data':data,
        'page_posts': page_posts,
        'page_range': page_range,})


@login_required(login_url='/login/')
def add_state(Request):
    if not Request.user.is_superuser:
        return HttpResponseForbidden("You don't have permission to access this page.")
    else:
        
        if(Request.method=="POST"):
            c=State()
            c.name=Request.POST.get('name')
            c.slug=slugify(c.name)
            c.save()
            return redirect("/admin/state")
        return render(Request,'superadmin/add-state.html')
    

@login_required(login_url='/login/')
def update_state(Request,id):
    if not Request.user.is_superuser:
        return HttpResponseForbidden("You don't have permission to access this page.")
    else:
        c=State.objects.get(id=id)
        
        if(Request.method=="POST"):
            c.name=Request.POST.get('name')
            c.slug=slugify(c.name)
            c.save()
            return redirect('/admin/state')
        return render(Request,'superadmin/update-state.html',{'data':c})
    

from django.shortcuts import redirect, get_object_or_404
from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required

@login_required(login_url='/login/')
def delete_state(request, id):
    if not request.user.is_superuser:
        return HttpResponseForbidden("You don't have permission to access this page.")

    # Get and delete location
    location = get_object_or_404(State, id=id)
    location.delete()

    # Redirect back to the referring page
    referer = request.META.get('HTTP_REFERER', '/admin/state')
    return redirect(referer)



#Location
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render
from django.http import HttpResponseForbidden
from .models import City, State  # Adjust imports according to your project

@login_required(login_url='/login/')
@user_passes_test(lambda u: u.is_superuser, login_url='/login/')
def city_page(request):
    # Get filter and search parameters
    status_filter = request.GET.get('status', 'all')
    search_query = request.GET.get('search', '')
    
    # Base queryset
    data = City.objects.all().order_by('-id')
    
    # Apply search filter (search by city name or state name)
    if search_query:
        data = data.filter(
            Q(name__icontains=search_query) |
            Q(state__name__icontains=search_query)
        )
    
    # Apply status filter
    if status_filter == 'highlighted':
        data = data.filter(highlight=True)
    elif status_filter == 'normal':
        data = data.filter(highlight=False)
    elif status_filter == 'filled-content':
        data = data.filter(heading__isnull=False)
    
    # Count statistics for stats cards (based on filtered data for counts)
    total_cities = City.objects.count()
    highlight_count = City.objects.filter(highlight=True).count()
    normal_count = City.objects.filter(highlight=False).count()
    states_count = State.objects.count() if State.objects.count() else 0
    
    # Get search result count
    search_result_count = data.count()
    
    # Pagination
    paginator = Paginator(data, 20)
    page_number = request.GET.get('page')
    page_posts = paginator.get_page(page_number)
    
    # Calculate page range for pagination
    current_page = page_posts.number
    total_pages = paginator.num_pages
    page_range = range(max(current_page - 2, 1), min(current_page + 3, total_pages + 1))
    
    return render(request, 'superadmin/city.html', {
        'page_posts': page_posts,
        'page_range': page_range,
        'total_cities': total_cities,
        'highlight_count': highlight_count,
        'normal_count': normal_count,
        'states_count': states_count,
        'current_status_filter': status_filter,
        'search_query': search_query,
        'search_result_count': search_result_count,
        'blank_heading_count': City.objects.filter(heading__isnull=True).count(),
        'filled_heading_count': City.objects.filter(heading__isnull=False).count(),
    })



@login_required(login_url='/login/')
def add_city(Request):
    if not Request.user.is_superuser:
        return HttpResponseForbidden("You don't have permission to access this page.")
    else:
        stateList=State.objects.all()
        if(Request.method=="POST"):
            c=City()
            c.state=State.objects.get(id=Request.POST.get('state'))
            c.name=Request.POST.get('name')
            c.slug=slugify(c.name)
            c.save()
            return redirect("/admin/city")
        return render(Request,'superadmin/add-city.html',{'stateList':stateList})
    

@login_required(login_url='/login/')
def update_city(request,id):
    if not request.user.is_superuser:
        return HttpResponseForbidden("You don't have permission to access this page.")
    else:
        stateList=State.objects.all()
        c=City.objects.get(id=id)
        
        if(request.method=="POST"):
            c.state=State.objects.get(id=request.POST.get('state'))
            c.name=request.POST.get('name')
            # c.slug=slugify(c.name)
            c.description = request.POST.get('description')
            c.heading = request.POST.get('title')
            c.meta_title = request.POST.get('meta_title')
            c.meta_description = request.POST.get('meta_description')
            c.meta_keyword = request.POST.get('meta_keyword')
            c.save()
            return redirect('/admin/city')
        return render(request,'superadmin/update-city.html',{'data':c,'stateList':stateList})
    

from django.shortcuts import redirect, get_object_or_404
from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required

@login_required(login_url='/login/')
def delete_city(request, id):
    if not request.user.is_superuser:
        return HttpResponseForbidden("You don't have permission to access this page.")

    # Get and delete location
    location = get_object_or_404(City, id=id)
    location.delete()

    # Redirect back to the referring page
    referer = request.META.get('HTTP_REFERER', '/admin/city')
    return redirect(referer)


#Business Operation
@login_required(login_url='/login/')
def business_page(Request):
    if not Request.user.is_superuser:
        return HttpResponseForbidden("You don't have permission to access this page.")
    else:
       
       data=Contractor.objects.all().order_by('-id')
   
       paginator = Paginator(data, 100)  # Show 10 posts per page
       page_number = Request.GET.get('page')
       page_posts = paginator.get_page(page_number)
       current_page = page_posts.number
       total_pages = paginator.num_pages
       page_range = range(max(current_page - 2, 1), min(current_page + 3, total_pages + 1))
       return render(Request,'superadmin/business.html',{'page_posts':page_posts,'page_range': page_range})



@login_required(login_url='/login/')
def admin_verify_business(request, id, status):
    
    if not request.user.is_superuser:
        return HttpResponseForbidden("You don't have permission to access this page.")
    
    contractor = get_object_or_404(Contractor, id=id)
    contractor.verified = status
    contractor.save()

    referer = request.META.get('HTTP_REFERER', '/admin/business')
    return redirect(referer)


@login_required(login_url='/login/')
def admin_featured_business(request, id, status):
    
    if not request.user.is_superuser:
        return HttpResponseForbidden("You don't have permission to access this page.")
    
    contractor = get_object_or_404(Contractor, id=id)
    contractor.featured = status
    contractor.save()

    referer = request.META.get('HTTP_REFERER', '/admin/business')
    return redirect(referer)


@login_required(login_url='/login/')
def delete_business(Request,id):
    if not Request.user.is_superuser:
        return HttpResponseForbidden("You don't have permission to access this page.")
    else:
        p = get_object_or_404(Contractor, id=id)
        p.delete()
        return redirect('/admin/business')



@login_required(login_url='/login')
def admin_search(request):
    data = Contractor.objects.all()
    search_query = ''
    
    if request.method == "POST":
        search_query = request.POST.get('name', '')
        request.session['search_query'] = search_query
    elif request.method == "GET":
        search_query = request.GET.get('name', request.session.get('search_query', ''))

    if search_query:
        data = Contractor.objects.filter(
            Q(name__icontains=search_query) |
            Q(address__icontains=search_query) |
            Q(phone__icontains=search_query) |
            Q(city__name__icontains=search_query) |
            Q(city__state__name__icontains=search_query)
        ).order_by('-id')
    
    
    
    paginator = Paginator(data, 100)  # Show 100 posts per page
    page_number = request.GET.get('page')
    page_posts = paginator.get_page(page_number)
    current_page = page_posts.number
    total_pages = paginator.num_pages
    page_range = range(max(current_page - 2, 1), min(current_page + 3, total_pages + 1))
    
    context = {
        'page_posts': page_posts,
        'page_range': page_range,
        
        'search_query': search_query,
    }
    
    return render(request, 'superadmin/business.html', context)




@user_passes_test(is_superuser, login_url='/login/')
def admin_add_new_business(request):
    msg = ''
    state_list = State.objects.all()

    if request.method == 'POST':
        phone = request.POST.get('phone')
        city_id = request.POST.get('city')
        
        city = City.objects.filter(id=city_id).first()
        
        if Contractor.objects.filter(phone=phone).exists():
            messages.error(request, "Phone Number already exists.")
            return render(request, 'superadmin/add-business.html', {
                'state_list': state_list, 'msg': msg
            })

        if not city:
            messages.error(request, "Please select city.")
            return render(request, 'superadmin/add-business.html', {
               'state_list': state_list, 'msg': msg
            })

        try:
            b = Contractor()
            b.city = city
            b.name = request.POST.get('name', '').strip().replace('/', '|').replace('\\', '|')
            b.address = request.POST.get('address', '').strip()
            b.phone = request.POST.get('phone', '').strip()
            b.email = request.POST.get('email', '').strip()
            b.password = request.POST.get('password', '')
            b.aboutus = request.POST.get('aboutus', '')

            uploaded_images = {
                "image1": request.FILES.get('image1'),
                "image2": request.FILES.get('image2'),
                "image3": request.FILES.get('image3'),
                "image4": request.FILES.get('image4'),
                "image5": request.FILES.get('image5'),
            }
            for field, image in uploaded_images.items():
                if image:
                    image_url = image_store("seller", image)
                    setattr(b, field, image_url)

            user = User(username=b.email)
            user.set_password(b.password)
            user.save()

            b.save()
            
            messages.success(request, "Business registered successfully!")
            return redirect('/admin/business')
        except Exception as e:
            messages.error(request, f"An error occurred: {str(e)}")

    return render(request, 'superadmin/add-business.html', {
       'state_list': state_list, 'msg': msg
    })


@login_required(login_url='/login/')
def admin_update_business(request,id):
    if not request.user.is_superuser:
        return HttpResponseForbidden("You don't have permission to access this page.")
    
    state_list = State.objects.all()
    data = get_object_or_404(Contractor, id=id)
    
    if request.method == 'POST':
        phone = request.POST.get('phone', '').strip()
        if Contractor.objects.filter(phone=phone).exclude(id=data.id).exists():
            messages.error(request, "Phone Number already exists.")
            return render(request, 'superadmin/update-business.html', {
                'state_list': state_list,
                'data': data,
            })

        data.name = request.POST.get('name', '').strip().replace('/', '|').replace('\\', '|')
        data.address = request.POST.get('address', '').strip()
        data.phone = phone
        data.aboutus = request.POST.get('aboutus', '')
        
        city_id = request.POST.get('city')
        if city_id:
            city = City.objects.filter(id=city_id).first()
            if city:
                data.city = city
        
        
        uploaded_images = {
            "image1": request.FILES.get('image1'),
            "image2": request.FILES.get('image2'),
            "image3": request.FILES.get('image3'),
            "image4": request.FILES.get('image4'),
            "image5": request.FILES.get('image5'),
        }
        for field, image in uploaded_images.items():
            if image:
                image_url = image_store("seller", image)
                setattr(data, field, image_url)
        
        try:
            data.save()
            messages.success(request, "Business updated successfully!")
            return redirect("/admin/business")
        except Exception as e:
            messages.error(request, f"An error occurred: {str(e)}")
    
    return render(request, 'superadmin/update-business.html', {
        'state_list': state_list,
        'data': data,
    })




@login_required(login_url='/login/')
@user_passes_test(is_superuser, login_url='/login/')
def admin_contact_us(request):
    # Efficiently count objects
    # Efficiently count objects
    
    
    # Fetch data with pagination
    data = Contact.objects.all().order_by('-id')  # Optimize with only('field1', 'field2') if needed
    paginator = Paginator(data, 100)  # Show 100 businesses per page
    page_number = request.GET.get('page')
    page_posts = paginator.get_page(page_number)
    
    # Calculate page range for pagination
    current_page = page_posts.number
    total_pages = paginator.num_pages
    page_range = range(max(current_page - 2, 1), min(current_page + 3, total_pages + 1))
    
    # Render template with context
    return render(request, 'superadmin/contact-us.html', {
        
        'page_posts': page_posts,
        'page_range': page_range,
    })



@login_required(login_url='/login/')
@user_passes_test(is_superuser, login_url='/login/')
def view_contact_us(request,id):
    # Efficiently count objects
    # Efficiently count objects
    
    
    # Fetch data with pagination
    data = get_object_or_404(Contact, id=id)
    data.status=True
    data.save()
    # Render template with context
    return render(request, 'superadmin/contact-details.html', {
        
        'data':data
    })



@login_required(login_url='/login/')
def delete_contact_us_message(request,id):
    if not request.user.is_superuser:
        return HttpResponseForbidden("You don't have permission to access this page.")
    else:
        p = get_object_or_404(Contact, id=id)
        p.delete()
        return redirect('/admin/contact-us')


#Blog
@login_required(login_url='/login/')
@user_passes_test(is_superuser, login_url='/login/')
def admin_blog(request):
    # Efficiently count objects
    data = Blog.objects.all().order_by('-id')
    if request.GET.get('status') == 'published':
        data=data.filter(status=True)
    if request.GET.get('status') == 'unpublished':
        data=data.filter(status=False)

    # Fetch data with pagination
      # Optimize with only('field1', 'field2') if needed
    paginator = Paginator(data, 100)  # Show 100 businesses per page
    page_number = request.GET.get('page')
    page_posts = paginator.get_page(page_number)
    
    # Calculate page range for pagination
    current_page = page_posts.number
    total_pages = paginator.num_pages
    page_range = range(max(current_page - 2, 1), min(current_page + 3, total_pages + 1))
    
    # Render template with context
    return render(request, 'superadmin/blog.html', {
        'page_posts': page_posts,
        'page_range': page_range,
        'published_count': Blog.objects.filter(status=True).count(),
        'unpublished_count': Blog.objects.filter(status=False).count(),
        'categories_count': BlogCategory.objects.count(),
    })



@login_required(login_url='/login/')
@user_passes_test(is_superuser, login_url='/login/')
def admin_add_blog(request):
    # Efficiently count objects
    
    
    # Fetch data with pagination
    categories = BlogCategory.objects.all().order_by('-id')
    if request.method=="POST":
        title = request.POST.get('title', '').strip()
        slug = request.POST.get('slug', '').strip() or slugify(title)
        category_id = request.POST.get('category')
        category_obj = BlogCategory.objects.filter(id=category_id).first() if category_id else None

        if not title:
            messages.error(request, "Title is required.")
            return render(request, 'superadmin/add-blog.html', {'categories': categories})

        if not category_obj:
            messages.error(request, "Please select a valid blog category.")
            return render(request, 'superadmin/add-blog.html', {'categories': categories})
        if Blog.objects.filter(slug=slug).exists():
            messages.error(request, "Slug already exists. Please choose another slug.")
            return render(request, 'superadmin/add-blog.html', {'categories': categories})

        blog = Blog()
        blog.category = category_obj
        uploaded_image = request.FILES.get('image')
        if uploaded_image:
            image_url = image_store("blog", uploaded_image)
            blog.image = image_url
        blog.title = title
        blog.slug = slug
        blog.heading = request.POST.get('heading', '').strip()
        blog.description = request.POST.get('description')
        blog.meta_description = request.POST.get('meta_description')
        blog.meta_keyword = request.POST.get('meta_keyword')
        blog.employee=request.user.first_name
        blog.save()
        messages.success(request, "Blog added successfully.")
        return redirect("/admin/blog")
        
    # Render template with context
    return render(request, 'superadmin/add-blog.html', {
        
        'categories': categories,
        
    })



@login_required(login_url='/login/')
@user_passes_test(is_superuser, login_url='/login/')
def admin_update_blog(request,id):
    # Efficiently count objects
    
    
    # Fetch data with pagination
    category = BlogCategory.objects.all().order_by('-id')
    blog = get_object_or_404(Blog, id=id)
    if request.method=="POST":
        title = request.POST.get('title', '').strip()
        slug = request.POST.get('slug', '').strip() or slugify(title)
        category_id = request.POST.get('category')
        category_obj = BlogCategory.objects.filter(id=category_id).first() if category_id else None

        if not title:
            messages.error(request, "Title is required.")
            return render(request, 'superadmin/update-blog.html', {'category': category, 'data': blog})

        if not category_obj:
            messages.error(request, "Please select a valid blog category.")
            return render(request, 'superadmin/update-blog.html', {'category': category, 'data': blog})

        if Blog.objects.filter(slug=slug).exclude(id=blog.id).exists():
            messages.error(request, "Slug already exists. Please choose another slug.")
            return render(request, 'superadmin/update-blog.html', {'category': category, 'data': blog})

        blog.category = category_obj
        uploaded_image = request.FILES.get('image')
        if uploaded_image:
            image_url = image_store("blog", uploaded_image)
            blog.image = image_url
        blog.title = title
        blog.slug = slug
        blog.heading = request.POST.get('heading', '').strip()
        blog.description = request.POST.get('description')
        blog.meta_description = request.POST.get('meta_description')
        blog.meta_keyword = request.POST.get('meta_keyword')
        blog.employee = request.user.first_name
        blog.save()
        messages.success(request, "Blog updated successfully.")
        return redirect("/admin/blog")
        
    # Render template with context
    return render(request, 'superadmin/update-blog.html', {
        
        'category': category,
        'data':blog
        
    })


@login_required(login_url='/login/')
@user_passes_test(is_superuser, login_url='/login/')
def admin_delete_blog(request,id):
    data = get_object_or_404(Blog, id=id)
    data.delete()
    messages.success(request, "Blog deleted successfully.")
    return redirect("/admin/blog")



@login_required(login_url='/login/')
def enquiry_details(request,id):
    if not request.user.is_superuser:
        return HttpResponseForbidden("You don't have permission to access this page.")
    try:
        # Fetch data with pagination
        data = Lead.objects.filter(id=id).first()
        data.status=False
        data.save()
        
    except:
        return HttpResponse("Invalid Operation...")
    return render(request,'superadmin/enquiry-details.html',{
        'data':data,

    })


@login_required(login_url='/login/')
def add_enquiry(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden("You don't have permission to access this page.")
    
    cities = City.objects.all()
    return render(request,'superadmin/add-enquiry.html',{
        'cities':cities
    })

@login_required(login_url='/login/')
def delete_enquiry(request, id):
    if not request.user.is_superuser:
        return HttpResponseForbidden("You don't have permission to access this page.")

    # Get and delete location
    location = get_object_or_404(Lead, id=id)
    location.delete()

    # Redirect back to the referring page
    referer = request.META.get('HTTP_REFERER', '/admin/enquiry')
    return redirect(referer)



from django.contrib.auth import logout
def logout_view(request):
    logout(request)
    return redirect('/login/')


@login_required(login_url='/login/')
def update_blog_status(request, id,status):
    if not request.user.is_superuser:
        return HttpResponseForbidden("You don't have permission to access this page.")
    
    blog = get_object_or_404(Blog, id=id)
    if status=="publish":
        blog.status = True
    elif status=="unpublish":
        blog.status = False
    blog.save()
    
    referer = request.META.get('HTTP_REFERER', '/admin/blog')
    return redirect(referer)



@login_required(login_url='/login/')
def update_city_status(request, id,status):
    if not request.user.is_superuser:
        return HttpResponseForbidden("You don't have permission to access this page.")
    
    blog = get_object_or_404(City, id=id)
    if status=="yes":
        blog.highlight = True
    elif status=="no":
        blog.highlight = False
    blog.save()
    
    referer = request.META.get('HTTP_REFERER', '/admin/city')
    return redirect(referer)
    
    