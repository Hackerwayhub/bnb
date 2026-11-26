# listings/urls.py
from django.urls import path
from . import views
from django.views.generic import TemplateView

urlpatterns = [
    # Home page - lists all properties
    path('', views.listing_list, name='home'),

    # Location-specific listings
    path('location/<str:location_slug>/', views.listing_list, name='listings_by_location'),

    # Submit new listing (now requires authentication)
    path('advertise/', views.submit_listing, name='advertise_bnb'),

    # User listing management (all require authentication)
    path('my-listings/', views.my_listings, name='my_bnb_listings'),
    path('edit/<int:listing_id>/', views.edit_listing, name='edit_bnb_listing'),
    path('delete/<int:listing_id>/', views.delete_listing, name='delete_listing'),

    path('invest/', views.invest_landing, name='invest_landing'),


path('welcomekenya/', views.safari_landing, name='safari_landing'),
    # Individual listing detail
    path('listing/<slug:slug>/', views.listing_detail, name='listing_detail'),

    # Booking pages
    path('book/<int:listing_id>/', views.booking_view, name='booking_form'),
    path('booking/confirmation/<int:booking_id>/', views.booking_confirmation, name='booking_confirmation'),

    # WhatsApp booking
    path('book-via-whatsapp/', views.book_via_whatsapp, name='whatsapp_booking'),
path('faq/', views.bnb_faq, name='bnb_faq'),
path('terms/', views.terms_page, name='terms_page'),
    # Property type URLs (clean URLs)



    path('property-type/<slug:property_type_slug>/', views.listings_by_property_type, name='listings_by_property_type'),

    # Keep legacy URLs for backward compatibility
    path('submit-listing/', views.submit_listing, name='submit_listing'),  # Legacy - redirects to advertise/
]