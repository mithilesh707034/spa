#pip install Django djangorestframework django-tinymce django-ratelimit django-request openpyxl XlsxWriter pandas numpy requests
from django.shortcuts import render
from .models import *
from django.core.paginator import Paginator
from django.shortcuts import render, get_object_or_404
from .models import Contractor
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.http import JsonResponse
from django.template.loader import render_to_string
from django.db.models import Q
from django.shortcuts import redirect
from django.contrib import messages
import json



import json
import requests
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django_ratelimit.decorators import ratelimit
import random





def extract_state(address):
    # 1️⃣ Direct state
    state = address.get("state")

    # 2️⃣ ISO fallback (Delhi fix)
    if not state:
        iso = address.get("ISO3166-2-lvl4", "")
        ISO_MAP = {
            "IN-DL": "Delhi",
            "IN-UP": "Uttar Pradesh",
            "IN-HR": "Haryana",
            "IN-RJ": "Rajasthan",
            "IN-MH": "Maharashtra",
            "IN-KA": "Karnataka",
            "IN-TN": "Tamil Nadu",
        }
        state = ISO_MAP.get(iso)

    return state or "Unknown"


@csrf_exempt
def get_user_location(request):
    if request.method != "POST":
        return JsonResponse({"error": "Invalid request"}, status=400)

    # 🚀 Session cache
    if request.session.get("user_city"):
        return JsonResponse({
            "city": request.session.get("user_city"),
            "state": request.session.get("user_state"),
            "cached": True
        })

    try:
        data = json.loads(request.body)
        lat = data.get("lat")
        lng = data.get("lng")

        if not lat or not lng:
            return JsonResponse({"city": None, "error": "Missing lat/lng"})

        # Reverse geocode
        url = f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lng}&format=json"
        headers = {"User-Agent": "rome-app"}

        res = requests.get(url, headers=headers, timeout=5).json()
        address = res.get("address", {})

        print("Address:", address)

        # ✅ Smart city extraction
        city = (
            address.get("city_district")
            or address.get("city")
            or address.get("town")
            or address.get("suburb")
            or address.get("county")
            or "Noida"
        ).strip()

        # ✅ Smart state extraction
        state = extract_state(address)

        # 💾 Save in session
        request.session["user_city"] = city
        request.session["user_state"] = state

        return JsonResponse({
            "city": city,
            "state": state,
            "cached": False
        })

    except requests.Timeout:
        return JsonResponse({"city": None, "error": "Timeout"})
    except Exception as e:
        return JsonResponse({"city": None, "error": str(e)})



from django.core.cache import cache
@ratelimit(key='ip', rate='10/m', block=True)
def home(request):
    user_city = request.session.get('user_city', 'New Delhi')
    user_state = request.session.get('user_state', 'Delhi')
    print("User City", user_city)
    print("User user_state", user_state)

    # ✅ SAFE CACHE KEY
    safe_city = user_city.replace(" ", "_").lower()
    cache_key = f"home_page_{safe_city}"

    cached = cache.get(cache_key)
    if cached:
        return render(request, 'front/index.html', cached)

    states = State.objects.only('id', 'name')
    cities = City.objects.filter(highlight=True).only('id', 'name')

    featured_services = Contractor.objects.filter(
        verified=True,
        featured=True,
    )[:8]

    blogs = Blog.objects.filter(status=True).only('id', 'title', 'slug', 'image').order_by('-id')[:4]
    

    data = {
        'states': states,
        'cities': cities,
        'featured_services': featured_services,
        'blogs': blogs,
        'user_city':user_city,
        'user_state':user_state,

    }

    cache.set(cache_key, data, 60 * 5)
    return render(request, 'front/index.html', data)



from django.shortcuts import redirect
from django.contrib import messages
from .models import City
@ratelimit(key='ip', rate='20/m', block=True)
def contractor_search(request):

    city_slug = request.GET.get("city")

    # Get city object
    city = City.objects.filter(slug=city_slug).select_related("state").first()
    if not city:
        messages.error(request, "City not found.")
        return redirect("home")

    # Check service exists

    # Redirect to SEO listing page
    return redirect(
        "listing_page",
        state=city.state.slug,
        city=city.slug
    )

def get_cities_by_state_id(request, state_id):
    cities = City.objects.filter(state__id = state_id).order_by("name")

    data = []
    for city in cities:
        data.append({
            "id": city.id,
            "name": city.name,
            "slug": city.slug
        })

    return JsonResponse({"cities": data})


def get_cities(request):
    cities = City.objects.all().order_by("name")

    data = []
    for city in cities:
        data.append({
            "name": city.name,
            "slug": city.slug
        })

    return JsonResponse({"cities": data})

def ajax_states(request):
    states = State.objects.all()

    html = render_to_string(
        'front/partials/states.html',
        {'states': states},
        request=request
    )

    return JsonResponse({'html': html})


def ajax_cities(request, state_id):
    cities = City.objects.filter(state_id=state_id)

    html = render_to_string(
        'front/partials/cities.html',
        {'cities': cities},
        request=request
    )

    return JsonResponse({'html': html})


def ajax_footer_services(request):

    html = render_to_string(
        'front/partials/footer_services.html',
        {
         "city": request.session.get("user_city",'New Delhi'),
          "state": request.session.get("user_state",'Delhi')},
        request=request
    )

    return JsonResponse({'html': html})

    
@ratelimit(key='ip', rate='20/m', block=True)
def listing_page(request, state, city):

    states = State.objects.all()

    # Attach first city slug to each state (for default redirect on state change)
    for s in states:
        first_city = City.objects.filter(state=s).order_by('id').first()
        s.first_city_slug = first_city.slug if first_city else ''

    cities = City.objects.filter(state__slug=state)

    selected_state = State.objects.filter(slug=state).first()
    selected_city = City.objects.filter(slug=city, state=selected_state).first() if selected_state else None

    if not selected_state:
        messages.error(request, 'State not found.')
        return redirect('home')
    if not selected_city:
        messages.error(request, 'City not found.')
        return redirect('home')

    contractors_queryset = Contractor.objects.filter(
        city__state__slug=state,
        city__slug=city,
        verified=True,
    ).order_by('-id')

    if not contractors_queryset.exists():
        contractors_queryset = Contractor.objects.filter(
            city__state__slug=state,
            verified=True,
        ).order_by('?')

    sort_by = request.GET.get('sort', 'Popular')

    if sort_by == 'Newest':
        contractors_queryset = contractors_queryset.order_by('-created_at')
    else:  # Popular (default) — no Rating sort since there's no rating field involved here
        contractors_queryset = contractors_queryset.order_by('-id')

    total_results = contractors_queryset.count()

    paginator = Paginator(contractors_queryset, 10)
    page_number = request.GET.get('page', 1)
    try:
        page_post = paginator.page(page_number)
    except PageNotAnInteger:
        page_post = paginator.page(1)
    except EmptyPage:
        page_post = paginator.page(paginator.num_pages)

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        html = render_to_string('front/partials/listing_items.html', {'page_post': page_post}, request=request)
        pagination_html = render_to_string('front/partials/pagination.html', {'page_post': page_post}, request=request)
        return JsonResponse({
            'html': html,
            'pagination_html': pagination_html,
            'total_results': total_results,
            'current_page': page_post.number,
            'num_pages': paginator.num_pages,
        })

    internal_cities = list(cities.exclude(id=selected_city.id))
    random.shuffle(internal_cities)

    context = {
        'page_post': page_post,
        'contractors': page_post.object_list,
        'states': states,
        'selected_state': selected_state,
        'selected_city': selected_city,
        'cities': cities,
        'total_results': total_results,
        'current_sort': sort_by,
        'internal_cities': internal_cities,
    }
    return render(request, 'front/listings.html', context)


@ratelimit(key='ip', rate='20/m', block=True)
def listing_details_page(request, state, city, name, id):
    data = Contractor.objects.filter(id=id,verified=True).first()
    if data:
        return render(request, 'front/listing-details.html', {'data': data})
    else:
        messages.error(request, "Listing not found.")
        return redirect('home')



from django.http import JsonResponse
from django.template.loader import render_to_string
from .models import Contractor

def load_more_similar(request):
    contractor_id = request.GET.get("id")
    page = int(request.GET.get("page", 1))

    data = Contractor.objects.get(id=contractor_id)

    similar = Contractor.objects.filter(
        city=data.city,
        services__in=data.services.all(),
        verified=True
    ).exclude(id=data.id).distinct()

    limit = 4
    start = (page - 1) * limit
    end = start + limit

    similar_data = similar[start:end]

    html = render_to_string(
        'front/partials/similar_contractor.html',
        {'similar_contractors': similar_data}
    )

    return JsonResponse({
        'html': html,
        'has_more': similar.count() > end
    })


def get_service_and_city(request):

    all_cities = list(City.objects.values('id', 'name', 'slug', 'state__slug'))
    return JsonResponse({
      
        'cities': all_cities,
    })


# views.py
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse

@csrf_exempt
@ratelimit(key='ip', rate='10/m', block=True)
def submit_enquiry(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        service_name = request.POST.get('service')
        city_name = request.POST.get('city')
        message = request.POST.get('message')

        # Validate service & city
      
        if not City.objects.filter(name=city_name).exists():
            return JsonResponse({'status':'error'})

        # Save enquiry
        Lead.objects.create(
            name=name,
            phone=phone,
           
            city=City.objects.get(name=city_name),
            message=message
        )
        return JsonResponse({'status':'success'})
    return JsonResponse({'status':'error'})




import re
from django.contrib import messages
from django.shortcuts import render, redirect
from .models import Contact
@ratelimit(key='ip', rate='10/m', block=True)
def contact_us(request):
    if request.method == "POST":
        name = request.POST.get("name")
        phone = request.POST.get("phone")
        subject = request.POST.get("subject")
        message = request.POST.get("message")

        if not name or not phone or not subject or not message:
            messages.error(request, "All fields are required!")
            return redirect("contact_us")

        # Indian mobile validation
        if not re.match(r'^[6-9]\d{9}$', phone):
            messages.error(request, "Enter a valid 10 digit Indian mobile number!")
            return redirect("contact_us")

        Contact.objects.create(
            name=name,
            phone=phone,
            subject=subject,
            message=message
        )

        messages.success(request, "Thank you! Our team will contact you shortly.")
        return redirect("/contact-us")

    return render(request, "front/contact.html")


@ratelimit(key='ip', rate='10/m', block=True)
def about_us(request):
    return render(request, 'front/about-us.html')

@ratelimit(key='ip', rate='10/m', block=True)
def privacy_policy(request):
    return render(request, 'front/privacy-policy.html')

@ratelimit(key='ip', rate='10/m', block=True)
def help_support(request):
    return render(request, 'front/help.html')

@ratelimit(key='ip', rate='10/m', block=True)
def blog(request, category):
    print("Category:", category)
    blog_categories = BlogCategory.objects.only('id', 'name', 'slug')
    if category == 'all':
        blogs = Blog.objects.filter(status=True).only('id', 'title', 'slug', 'image','created_at').order_by('-id')
    else:
         blogs = Blog.objects.filter(category__slug=category,status=True).only('id', 'title', 'slug', 'image','created_at').order_by('-id')
    
    #pagination
    paginator = Paginator(blogs, 12)  # Show 5 blogs per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'front/blog.html', {'blog_categories': blog_categories, 'page_obj': page_obj})

@ratelimit(key='ip', rate='10/m', block=True)
def blog_detail(request, slug):
    blog = get_object_or_404(Blog, slug=slug)
    releated_blogs = Blog.objects.filter(category=blog.category,status=True).exclude(id=blog.id).only('title', 'slug')[:4]
    return render(request, 'front/blog-details.html', {'blog': blog, 'related_blogs': releated_blogs})


from django.http import JsonResponse
from django.template.loader import render_to_string

def ajax_book_services(request):
    
    html = render_to_string(
        'front/partials/book_services.html',
        { 
         "city": request.session.get("user_city", 'New Delhi'),
          "state": request.session.get("user_state", 'Delhi')},
        request=request
    )
    return JsonResponse({'html': html})

def ajax_also_read_blog(request):
    blogs = Blog.objects.filter(status=True).only('id', 'title', 'slug', 'image','created_at').order_by('-id')[:4]
    html = render_to_string(
        'front/partials/also_read_blog.html',
        {'blogs': blogs},
        request=request
    )
    return JsonResponse({'html': html})




def custom_404(request, exception):
    return render(request, "front/404.html", status=404)


from django.shortcuts import render, redirect
from django.db import models
from django.contrib import messages
from django_ratelimit.decorators import ratelimit
from django.contrib.auth.models import User
from django.contrib.auth import login

@ratelimit(key='ip', rate='10/m', block=True)
def signup_page(request):
    
   
    states = State.objects.all().only('id', 'name', 'slug').order_by('name')

    

    if request.method == "POST":
        city_id = request.POST.get('city')
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        password = request.POST.get('password')

        if not all([city_id, name, phone, password]):
            messages.error(request, "All fields are required.")
            return redirect('/signup')



        # ✅ check user exists
        if User.objects.filter(username=phone).exists():
            messages.warning(request, "User already exists.")
            return redirect('/login')

        # ✅ create user (auto hash password)
        user = User.objects.create_user(
            username=phone,
            password=password
        )
        city=City.objects.filter(id=city_id).first()

        # ✅ create contractor
        contractor = Contractor.objects.create(
            phone=phone,
            city=city,
            name=name,
            password=password
        )

        # 🔥 AUTO LOGIN
        login(request, user)

        messages.success(request, "Signup successful!")
        return redirect('/company/dashboard')  # 👈 direct dashboard

    context = {
        'states': states,
       
        'total_contractors': Contractor.objects.filter(verified=True).count(),
        'total_cities': City.objects.values('state').distinct().count(),
        
    }

    return render(request, 'front/signup.html', context)

from django.http import HttpResponse
from django.template.loader import render_to_string
def sitemap_page(request):
    business = Contractor.objects.filter(verified=True).only('id','name','city')
    xml_content = render_to_string('front/sitemap.xml', {'business': business})
    return HttpResponse(xml_content, content_type='application/xml')


from django.http import HttpResponse
from django.template.loader import render_to_string
def listing_sitemap_page(request):
    cities = City.objects.all()
    
    xml_content = render_to_string('front/listing-sitemap.xml', {'cities': cities})
    return HttpResponse(xml_content, content_type='application/xml')

def blog_sitemap_page(request):
    blog = Blog.objects.filter(status=True).only('slug')
    xml_content = render_to_string('front/blog-sitemap.xml', {'blog': blog})
    return HttpResponse(xml_content, content_type='application/xml')


def robots_txt(request):
    return render(request,'front/robots.txt', content_type='text/plain')


from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages


def login_page(request):

    if request.user.is_authenticated:
        return redirect('/')

    if request.method == "POST":

        email = request.POST.get('email')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=email,
            password=password
        )

        if user is not None:
            login(request, user)

            messages.success(
                request,
                "Login Successful"
            )

            next_url = request.GET.get('next')

            if next_url:
                return redirect(next_url)

            return redirect('/admin/dashboard')

        else:
            messages.error(
                request,
                "Invalid Email or Password"
            )

    return render(
        request,
        'front/login.html'
    )


def logout_view(request):

    logout(request)

    messages.success(
        request,
        "Logged Out Successfully"
    )

    return redirect('login')

