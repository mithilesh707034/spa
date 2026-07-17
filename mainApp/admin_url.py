from django.contrib import admin
from django.urls import path
from mainApp import superadmin

urlpatterns = [ 
    #Admin Opertaion
    path('dashboard/',superadmin.admin_dashboard),
    path('dashboard-count/', superadmin.dashboard_count, name='dashboard_count'),

    #State
    path('state/',superadmin.state_page),
    path('add-state/',superadmin.add_state),
    path('update-state/<int:id>/',superadmin.update_state),
    path('delete-state/<int:id>/',superadmin.delete_state),
    
    #City
    path('city/',superadmin.city_page),
    path('add-city/',superadmin.add_city),
    path('update-city/<int:id>/',superadmin.update_city),
    path('delete-city/<int:id>/',superadmin.delete_city),

    
    
    #Business
    path('business/',superadmin.business_page),
    path('delete-business/<int:id>/',superadmin.delete_business),
    path('add-new-businesss/',superadmin.admin_add_new_business),
    path('update-business/<int:id>/',superadmin.admin_update_business),
    path('verify-business/<int:id>/<str:status>/',superadmin.admin_verify_business),
    path('featured-business/<int:id>/<str:status>/',superadmin.admin_featured_business),
    #Search
    path('search/',superadmin.admin_search),


    #contact us
    path('contact-us/',superadmin.admin_contact_us),
    path('views-contact-us/<int:id>/',superadmin.view_contact_us),
    path('delete-contact-us-message/<int:id>/',superadmin.delete_contact_us_message),

    #Product
    path('blog/',superadmin.admin_blog),
    path('add-blog/',superadmin.admin_add_blog),
    path('update-blog/<int:id>/',superadmin.admin_update_blog),
    path('delete-blog/<int:id>/',superadmin.admin_delete_blog),
   

    path('enquiry-details/<int:id>/',superadmin.enquiry_details),
    path('add-enquiry/',superadmin.add_enquiry),
    path('delete-enquiry/<int:id>/',superadmin.delete_enquiry),
    path('logout/',superadmin.logout_view, name='logout'),
    path('update-blog-status/<int:id>/<str:status>/',superadmin.update_blog_status, name='update_blog_status'),
    path('update-city-status/<int:id>/<str:status>/',superadmin.update_city_status, name='update_city_status'),


]
