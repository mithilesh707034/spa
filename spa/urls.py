
from django.contrib import admin
from django.urls import path,include
from mainApp import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admins/', admin.site.urls),
    path('', views.home, name='home'),  # Serve SPA
    
    #Superadmin url
    path('admin/', include('mainApp.admin_url')),
    

    path('sitemap.xml/', views.sitemap_page, name='sitemap_page'),
    path('listing-sitemap.xml/', views.listing_sitemap_page, name='listing_sitemap_page'),
    path('blog-sitemap.xml/', views.blog_sitemap_page, name='blog_sitemap_page'),
    path('robots.txt/', views.robots_txt, name='robots_txt'),

    # Legacy AJAX endpoints (keep for backward compatibility)
    path('ajax/states/', views.ajax_states, name='ajax_states'),
    path('ajax/cities/<int:state_id>/', views.ajax_cities, name='ajax_cities'),
    path('ajax/footer-services/', views.ajax_footer_services, name='ajax_footer_services'),
    path("search/", views.contractor_search, name="contractor_search"),
    path("ajax/get-cities/", views.get_cities, name="get_cities"),
    path('load-more-similar/', views.load_more_similar, name='load_more_similar'),
    path('get-service-and-city/', views.get_service_and_city, name='get_service_and_city'),
    path('submit-enquiry/', views.submit_enquiry, name='submit_enquiry'),
    path('get-user-location/',views.get_user_location),

    path('contact-us/', views.contact_us, name='contact_us'),
    path('about-us/', views.about_us, name='about_us'),
    path('privacy-policy/', views.privacy_policy, name='privacy_policy'),
    path('login/', views.login_page, name='login_page'),
   

    path('get-cities/<int:state_id>/', views.get_cities_by_state_id, name='get_cities_by_state_id'),
    path('signup/', views.signup_page, name='signup_page'),
    

    path('blog/<str:category>/', views.blog, name='blog'),
    path('blog-details/<slug:slug>/', views.blog_detail, name='blog_detail'),
    path('ajax_book_services/', views.ajax_book_services, name='ajax_book_services'),
    path('ajax_also_read_blog/', views.ajax_also_read_blog, name='ajax_also_read_blog'),
    path('<str:state>/<str:city>/',views.listing_page,name="listing_page"),
    path('<str:state>/<str:city>/<str:name>-<int:id>/',views.listing_details_page,name="listing_details_page"),
    
]+static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)+static(settings.STATIC_URL,document_root=settings.STATIC_ROOT)
handler404 = "mainApp.views.custom_404"
