# listings/urls.py
from django.views.generic import RedirectView
from django.urls import path
from . import views
from django.views.generic import TemplateView

urlpatterns = [
    path('listings/', RedirectView.as_view(url='/', permanent=False)),
    path('listings', RedirectView.as_view(url='/', permanent=False)),
    # ── MASTER LIST (all 3 categories, with filters) ──
    path('', views.listing_list, name='home'),

    # ── THREE CATEGORY PAGES ──
    path('bnb/', views.bnb_list, name='bnb_list'),
    path('safari/', views.safari_list, name='safari_list'),
    path('holiday-homes/', views.holiday_homes_list, name='holiday_homes_list'),

    # Location-specific listings (stays master view — all categories)
    path('location/<str:location_slug>/', views.listing_list, name='listings_by_location'),

    # Submit new listing
    path('advertise/', views.submit_listing, name='advertise_bnb'),

    # User listing management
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
    path('book-via-whatsapp/', views.book_via_whatsapp, name='whatsapp_booking'),

    path('faq/', views.bnb_faq, name='bnb_faq'),
    path('terms/', views.terms_page, name='terms_page'),

    # Property type URLs
    path('property-type/<slug:property_type_slug>/', views.listings_by_property_type, name='listings_by_property_type'),

    # Legacy
    path('submit-listing/', views.submit_listing, name='submit_listing'),
]