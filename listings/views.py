# listings/views.py
import random
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Case, When, IntegerField, F
from django.db.models.functions import Coalesce
from django.contrib.auth.decorators import login_required
from django.conf import settings
import json
from django.http import HttpResponse
from django.views.decorators.http import require_GET
from .forms import ListingSubmissionForm, BookingForm
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from .models import Listing, Booking
import logging
from django.urls import reverse
from django.templatetags.static import static

from decimal import Decimal
import urllib.parse

# Set up logger
logger = logging.getLogger(__name__)


# ============================================================================
# CATEGORY CONFIGURATION
# ============================================================================
CATEGORY_MAP = {
    'bnb': {
        'transaction_types': ['shortlet', 'bnb'],
        'name': 'BnB ',
        'tagline': 'Studios, apartments & city stays',
        'icon': 'fa-building-user',
        'accent': '#D32F2F',
        'seo_heading': 'BnB, Staycations & Holiday Homes in Kenya',
        'url_name': 'bnb_list',
    },

    'safari': {
        # Staycations category now also displays BnB / shortlet listings
        'transaction_types': ['safari_stay', 'shortlet', 'bnb'],
        'name': 'Staycations',
        'tagline': 'Staycations, Lodges, & safari stays',
        'icon': 'fa-binoculars',
        'accent': '#8B5A2B',
        'seo_heading': 'Staycations, Lodges, Safari Stays & BnBs',
        'url_name': 'safari_list',
    },

    'holiday': {
        'transaction_types': ['holiday_home'],
        'name': 'Holiday Homes',
        'tagline': 'Villas & beach houses',
        'icon': 'fa-umbrella-beach',
        'accent': '#2E7D32',
        'seo_heading': 'Holiday Homes in Kenya',
        'url_name': 'holiday_homes_list',
    },
}

VALID_CATEGORIES = list(CATEGORY_MAP.keys()) + ['all']


# ============================================================================
# HELPER: build the category chip list for templates
# ============================================================================
def build_category_chips():
    chips = []
    for key, meta in CATEGORY_MAP.items():
        try:
            href = reverse(meta['url_name'])
        except Exception:
            href = f'?category={key}'
        chips.append({
            'code': key,
            'name': meta['name'],
            'icon': meta['icon'],
            'href': href,
        })
    return chips


# ============================================================================
# HELPER FUNCTIONS - Shared logic for all listing views
# ============================================================================

def get_filtered_listings(request, base_queryset=None, **kwargs):
    if base_queryset is None:
        base_queryset = Listing.objects.filter(is_approved=True)

    location = kwargs.get('location') or request.GET.get('location')
    property_type = kwargs.get('property_type') or request.GET.get('property_type')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    listing_type = request.GET.get('listing_type', 'all')

    if location and location != 'all':
        base_queryset = base_queryset.filter(location=location)
    if property_type:
        base_queryset = base_queryset.filter(property_type=property_type)
    if min_price:
        base_queryset = base_queryset.filter(price_per_night__gte=min_price)
    if max_price:
        base_queryset = base_queryset.filter(price_per_night__lte=max_price)
    if listing_type and listing_type != 'all':
        base_queryset = base_queryset.filter(listing_type=listing_type)

    return base_queryset


def prepare_listing_context(request, queryset, context_extra=None, category=None):
    if category is None:
        category = request.GET.get('category', 'all')
    if category not in VALID_CATEGORIES:
        category = 'all'

    random_seed = request.session.get('random_seed', random.randint(1, 1000000))
    request.session['random_seed'] = random_seed + 1

    all_listings = list(queryset)

    featured_listings = [l for l in all_listings if l.listing_type == 'featured']
    non_featured_listings = [l for l in all_listings if l.listing_type != 'featured']

    random.seed(random_seed)
    random.shuffle(featured_listings)
    random.shuffle(non_featured_listings)
    all_listings_shuffled = featured_listings + non_featured_listings

    bnb_section = safari_section = holiday_section = None
    page_obj = None
    listings_for_template = []

    if category == 'all':
        # No dedup: BnB / shortlet listings now appear in BOTH the BnB
        # section and the Staycations section on the homepage, because
        # CATEGORY_MAP['safari'] includes 'shortlet' and 'bnb'.
        def _section(types, limit=6):
            items = [
                l for l in all_listings_shuffled
                if l.transaction_type in types
            ]
            return items[:limit]

        bnb_section     = _section(CATEGORY_MAP['bnb']['transaction_types'])
        safari_section  = _section(CATEGORY_MAP['safari']['transaction_types'])
        holiday_section = _section(CATEGORY_MAP['holiday']['transaction_types'])

        listings_for_template = bnb_section + safari_section + holiday_section
    else:
        paginator = Paginator(all_listings_shuffled, 9)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        listings_for_template = page_obj.object_list

    total_listings = len(all_listings_shuffled)
    featured_count = len(featured_listings)
    free_count = len(non_featured_listings)

    featured_slider_listings = featured_listings[:3]
    if not featured_slider_listings:
        featured_slider_listings = non_featured_listings[:3]

    all_location_choices = Listing.LOCATIONS
    locations_with_slugs = []
    location_choices_dict = dict(all_location_choices)

    for location_code, loc_display_name in all_location_choices:
        slug = location_code.lower()
        locations_with_slugs.append({
            'code': location_code,
            'name': loc_display_name,
            'slug': slug,
            'url': f'/location/{slug}/',
        })

    categories = build_category_chips()

    context = {
        'listings': listings_for_template,
        'page_obj': page_obj,
        'category': category,
        'category_meta': CATEGORY_MAP.get(category),
        'categories': categories,
        'bnb_section': bnb_section,
        'safari_section': safari_section,
        'holiday_section': holiday_section,
        'all_locations': locations_with_slugs,
        'location_choices_dict': location_choices_dict,
        'property_types': Listing.PROPERTY_TYPES,
        'listing_types': Listing.LISTING_TYPE_CHOICES,
        'total_listings': total_listings,
        'featured_count': featured_count,
        'free_count': free_count,
        'featured_listings': featured_slider_listings,
        'featured_price': 1000.00,
        'current_filters': {
            'location': request.GET.get('location', 'all'),
            'property_type': request.GET.get('property_type'),
            'listing_type': request.GET.get('listing_type', 'all'),
            'min_price': request.GET.get('min_price'),
            'max_price': request.GET.get('max_price'),
            'category': category,
        },
    }

    if context_extra:
        context.update(context_extra)

    return context


def get_location_slug_mappings():
    LOCATION_SLUGS = {}
    for location_code, location_display_name in Listing.LOCATIONS:
        slug = location_code.lower()
        LOCATION_SLUGS[slug] = location_code
    return LOCATION_SLUGS


def get_property_type_slug_mappings():
    PROPERTY_TYPE_SLUGS = {}
    for code, display_name in Listing.PROPERTY_TYPES:
        PROPERTY_TYPE_SLUGS[code] = code
    return PROPERTY_TYPE_SLUGS


# ============================================================================
# MAIN LISTING VIEWS
# ============================================================================

def listing_list(request, location_slug=None):
    category = request.GET.get('category', 'all')
    if category not in VALID_CATEGORIES:
        category = 'all'

    LOCATION_SLUGS = get_location_slug_mappings()
    location_choices_dict = dict(Listing.LOCATIONS)

    if location_slug:
        selected_location = LOCATION_SLUGS.get(location_slug)
        location_specific = True
    else:
        selected_location = request.GET.get('location', 'all')
        location_specific = False

    display_location_name = 'All Locations'
    if selected_location and selected_location != 'all':
        display_location_name = location_choices_dict.get(
            selected_location, selected_location.title()
        )

    current_location_slug = None
    if selected_location and selected_location != 'all':
        for slug, code in LOCATION_SLUGS.items():
            if code == selected_location:
                current_location_slug = slug
                break

    base_qs = Listing.objects.filter(is_approved=True)
    if category != 'all':
        base_qs = base_qs.filter(
            transaction_type__in=CATEGORY_MAP[category]['transaction_types']
        )

    queryset = get_filtered_listings(
        request, base_queryset=base_qs, location=selected_location
    )

    if category != 'all':
        cat_name = CATEGORY_MAP[category]['name']
        if selected_location != 'all':
            title = f'{cat_name} in {display_location_name} | bnb.co.ke'
            meta = (
                f'Browse verified {cat_name.lower()} in {display_location_name}. '
                f'Photos, amenities, and instant WhatsApp booking.'
            )
        else:
            title = f'{cat_name} in Kenya | bnb.co.ke'
            meta = (
                f'Browse verified {cat_name.lower()} across Kenya — '
                f'Nairobi, Mombasa, Diani, Maasai Mara and more.'
            )
    else:
        if selected_location != 'all':
            title = f'BnB, staycations & holiday homes in {display_location_name}'
            meta = (
                f'BnB, staycations & holiday homes in {display_location_name}. '
                f'Browse verified listings with photos, amenities, and booking details.'
            )
        else:
            title = 'BnB, staycations & holiday homes in Kenya!'
            meta = (
                'BnB, staycations & holiday homes  in Kenya! '
                'Browse verified listings with photos, amenities, and booking details.'
            )

    context_extra = {
        'selected_location': selected_location,
        'selected_listing_type': request.GET.get('listing_type', 'all'),
        'location_name': display_location_name,
        'current_location_slug': current_location_slug,
        'location_specific': location_specific,
        'page_type': 'location',
        'title': title,
        'meta_description': meta,
    }

    context = prepare_listing_context(
        request, queryset, context_extra, category=category
    )
    return render(request, 'listings/listings.html', context)


def listings_by_property_type(request, property_type_slug):
    PROPERTY_TYPE_SLUGS = get_property_type_slug_mappings()
    all_property_types = dict(Listing.PROPERTY_TYPES)

    property_code = PROPERTY_TYPE_SLUGS.get(property_type_slug)
    if not property_code:
        messages.error(request, 'Invalid property type')
        return redirect('home')

    property_display_name = all_property_types.get(
        property_code, property_code.replace('_', ' ').title()
    )

    category = request.GET.get('category', 'all')
    if category not in VALID_CATEGORIES:
        category = 'all'

    selected_location = request.GET.get('location', 'all')
    location_name = ''
    if selected_location and selected_location != 'all':
        location_dict = dict(Listing.LOCATIONS)
        location_name = location_dict.get(
            selected_location, selected_location.title()
        )

    LOCATION_SLUGS = get_location_slug_mappings()
    current_location_slug = None
    if selected_location and selected_location != 'all':
        for slug, code in LOCATION_SLUGS.items():
            if code == selected_location:
                current_location_slug = slug
                break

    base_qs = Listing.objects.filter(is_approved=True)
    if category != 'all':
        base_qs = base_qs.filter(
            transaction_type__in=CATEGORY_MAP[category]['transaction_types']
        )

    queryset = get_filtered_listings(
        request, base_queryset=base_qs, property_type=property_code
    )

    context_extra = {
        'property_code': property_code,
        'property_name': property_display_name,
        'property_type_slug': property_type_slug,
        'selected_location': selected_location,
        'selected_listing_type': request.GET.get('listing_type', 'all'),
        'location_name': location_name,
        'current_location_slug': current_location_slug,
        'page_type': 'property_type',
        'is_property_type_page': True,
        'title': f'{property_display_name} ~ BnB.co.ke',
        'page_title': f'{property_display_name} ~ BnB.co.ke',
        'meta_description': (
            f'Find the best {property_display_name} properties in Kenya. '
            f'Browse listings for bnb, staycations, and shortlet.'
        ),
    }

    context = prepare_listing_context(
        request, queryset, context_extra, category=category
    )
    return render(request, 'listings/listings.html', context)


# ============================================================================
# DEDICATED CATEGORY VIEWS — /bnb/, /safari/, /holiday-homes/
# ============================================================================

def _category_page(request, category_key, template='listings/listings.html'):
    LOCATION_SLUGS = get_location_slug_mappings()
    location_choices_dict = dict(Listing.LOCATIONS)

    selected_location = request.GET.get('location', 'all')
    display_location_name = 'All Locations'
    if selected_location and selected_location != 'all':
        display_location_name = location_choices_dict.get(
            selected_location, selected_location.title()
        )

    current_location_slug = None
    if selected_location and selected_location != 'all':
        for slug, code in LOCATION_SLUGS.items():
            if code == selected_location:
                current_location_slug = slug
                break

    base_qs = Listing.objects.filter(
        is_approved=True,
        transaction_type__in=CATEGORY_MAP[category_key]['transaction_types'],
    )
    queryset = get_filtered_listings(
        request, base_queryset=base_qs, location=selected_location
    )

    cat_name = CATEGORY_MAP[category_key]['name']

    context_extra = {
        'category': category_key,
        'category_meta': CATEGORY_MAP[category_key],
        'selected_location': selected_location,
        'selected_listing_type': request.GET.get('listing_type', 'all'),
        'location_name': display_location_name,
        'current_location_slug': current_location_slug,
        'location_specific': False,
        'page_type': 'category',
        'title': (
            f'{cat_name} in {display_location_name} | bnb.co.ke'
            if selected_location != 'all'
            else f'{cat_name} in Kenya | bnb.co.ke'
        ),
        'meta_description': (
            f'Browse verified {cat_name.lower()} '
            f'{"in " + display_location_name if selected_location != "all" else "across Kenya"}. '
            f'Photos, amenities, instant WhatsApp booking.'
        ),
    }

    context = prepare_listing_context(
        request, queryset, context_extra, category=category_key
    )
    return render(request, template, context)


def bnb_list(request):
    return _category_page(request, 'bnb', template='listings/bnb.html')


def safari_list(request):
    return _category_page(request, 'safari', template='listings/staycations.html')


def holiday_homes_list(request):
    return _category_page(request, 'holiday', template='listings/holidayhomes.html')


# ============================================================================
# LISTING MANAGEMENT VIEWS
# ============================================================================
@login_required
def submit_listing(request):
    if request.method == 'POST':
        form = ListingSubmissionForm(request.POST, request.FILES, user=request.user)

        if not form.is_valid():
            print("Form errors:", form.errors.as_json())
            print("Form non-field errors:", form.non_field_errors())

            for field, errors in form.errors.items():
                for error in errors:
                    if field == '__all__':
                        messages.error(request, f"Error: {error}")
                    else:
                        field_label = form.fields[field].label if field in form.fields else field
                        messages.error(request, f"{field_label}: {error}")

            context = {
                'form': form,
                'title': 'Submit New Listing | bnb.co.ke',
                'featured_price': 1000.00,
            }
            return render(request, 'listings/create_listing.html', context)

        try:
            listing = form.save(commit=False)
            listing_type = form.cleaned_data.get('listing_type', 'free')

            listing.listing_type = listing_type
            listing.is_featured = (listing_type == 'featured')

            if listing_type == 'featured':
                listing.featured_payment_amount = 1000.00

            if not listing.host_name and request.user:
                full_name = f"{request.user.first_name} {request.user.last_name}".strip()
                listing.host_name = full_name if full_name else request.user.username

            if not listing.host_email and request.user:
                listing.host_email = request.user.email

            listing.save()
            form.save_m2m()

            # ============================================================
            # EMAILS — admin notification + host confirmation (plain text)
            # ============================================================
            approval_window = "2 hours" if listing_type == 'featured' else "24 hours"
            admin_url = request.build_absolute_uri(
                f"/admin/listings/listing/{listing.id}/change/"
            )
            public_url = request.build_absolute_uri(listing.get_absolute_url())
            my_listings_url = request.build_absolute_uri(
                reverse('my_bnb_listings')
            )

            # ---- 1) Admin notification ----
            try:
                admin_recipients = getattr(
                    settings, 'LISTING_NOTIFY_EMAILS',
                    ['booking.bnb.co.ke@gmail.com']
                )
                admin_subject = f'New listing submitted: {listing.title}'
                admin_message = (
                    f'A new listing has been submitted and is awaiting review.\n\n'
                    f'Title: {listing.title}\n'
                    f'Type: {listing.get_property_type_display()}\n'
                    f'Category: {listing.get_transaction_type_display()}\n'
                    f'Location: {listing.get_location_display()} — {listing.specific_location}\n'
                    f'Host: {listing.host_name} ({listing.host_email or "no email"})\n'
                    f'Phone: {listing.host_phone} / WhatsApp: {listing.host_whatsapp}\n'
                    f'Listing type: {listing.listing_type}\n'
                    f'Price: {listing.price or "—"}\n\n'
                    f'Review in admin: {admin_url}\n'
                    f'Public page (once approved): {public_url}\n'
                )

                send_mail(
                    subject=admin_subject,
                    message=admin_message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=admin_recipients,
                    fail_silently=False,
                )
                logger.info(
                    f'New-listing admin email sent for listing {listing.id} '
                    f'to {admin_recipients}'
                )
            except Exception as e:
                logger.exception(
                    f'Failed to send new-listing admin email for listing '
                    f'{listing.id}: {e}'
                )

            # ---- 2) Host confirmation ----
            if listing.host_email:
                try:
                    host_subject = f'We received your listing: {listing.title}'
                    featured_note = (
                        'You will be contacted about payment for the featured '
                        'placement before it goes live.\n\n'
                        if listing_type == 'featured' else ''
                    )
                    host_message = (
                        f'Hi {listing.host_name},\n\n'
                        f'Thanks for submitting "{listing.title}" on bnb.co.ke.\n\n'
                        f'Our team will review it and approve it within '
                        f'{approval_window}.\n\n'
                        f'{featured_note}'
                        f'You can track its status here: {my_listings_url}\n\n'
                        f'Questions? Just reply to this email or call '
                        f'+254798246467.\n\n'
                        f'— The bnb.co.ke team'
                    )

                    send_mail(
                        subject=host_subject,
                        message=host_message,
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=[listing.host_email],
                        fail_silently=False,
                    )
                    logger.info(
                        f'Host confirmation email sent for listing '
                        f'{listing.id} to {listing.host_email}'
                    )
                except Exception as e:
                    logger.exception(
                        f'Failed to send host confirmation email for listing '
                        f'{listing.id}: {e}'
                    )

            # ---- Success messages for the host (UI) ----
            if listing_type == 'featured':
                messages.success(
                    request,
                    f'🎉 Your FEATURED property listing has been submitted successfully! '
                    f'Please pay KES 1,000 to activate your featured listing. '
                    f'Once payment is confirmed, your listing will appear at the TOP of search results '
                    f'and will be approved within 2 hours.'
                )
            else:
                messages.success(
                    request,
                    '🎉 Your FREE property listing has been submitted successfully! '
                    'It will be reviewed by our team and approved within 24 hours. '
                    'You will be notified once it\'s live.'
                )

            return redirect('my_bnb_listings')

        except Exception as e:
            messages.error(request, f'An error occurred while saving: {str(e)}')
            import traceback
            traceback.print_exc()

            context = {
                'form': form,
                'title': 'Submit Listing ~ BnB.co.ke',
                'page_title': 'Submit listing ~ BnB.co.ke',
                'featured_price': 3000.00,
            }
            return render(request, 'listings/create_listing.html', context)

    else:
        form = ListingSubmissionForm(user=request.user)

    context = {
        'form': form,
        'title': 'Submit Listing | bnb.co.ke',
        'page_title': 'Submit Listing | bnb.co.ke',
        'featured_price': 3000.00,
    }
    return render(request, 'listings/create_listing.html', context)

def book_via_whatsapp(request):
    context = {
        'page_title': 'Book via WhatsApp ~ BnB.co.ke',
        'title': 'Book via WhatsApp ~ BnB.co.ke',
        'meta_description': (
            'Book your property directly on WhatsApp. '
            'Chat with hosts instantly, get quick responses.'
        ),
        'whatsapp_number': '+254798246467',
    }
    return render(request, 'listings/book_via_whatsapp.html', context)


def booking_view(request, listing_id):
    """
    Legacy booking page — now redirects to the listing detail page,
    where the progressive booking sheet handles booking in-page.

    Any old bookmark, email link, or external link to /book/<id>/ will
    land on the listing detail page with the sheet ready to open.
    """
    listing = get_object_or_404(Listing, id=listing_id)
    return redirect('listing_detail', slug=listing.slug)


def booking_confirmation(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    listing = booking.listing

    if booking.check_in and booking.check_out:
        check_in_formatted = booking.check_in.strftime('%B %d, %Y')
        check_out_formatted = booking.check_out.strftime('%B %d, %Y')
        number_of_nights = (booking.check_out - booking.check_in).days
    else:
        check_in_formatted = 'Not specified'
        check_out_formatted = 'Not specified'
        number_of_nights = 0

    total_price_formatted = (
        f"{booking.total_price:,.2f}"
        if booking.total_price
        else 'N/A'
    )

    context = {
        'booking': booking,
        'listing': listing,
        'booking_ref': f"BK{booking.id:06d}",
        'check_in_formatted': check_in_formatted,
        'check_out_formatted': check_out_formatted,
        'total_price_formatted': total_price_formatted,
        'number_of_nights': number_of_nights,
        'title': f'Booking Confirmation - BK{booking.id:06d} | Bnb.co.ke',
        'page_title': f'Booking Confirmation - BK{booking.id:06d} | Bnb.co.ke',
    }
    return render(request, 'booking_confirmation.html', context)


@login_required
def my_listings(request):
    listings = Listing.objects.filter(user=request.user).order_by('-created_at')

    active_listings = listings.filter(is_approved=True)
    pending_review_listings = listings.filter(is_approved=False)
    featured_listings = listings.filter(listing_type='featured')
    free_listings = listings.exclude(listing_type='featured')

    context = {
        'listings': listings,
        'active_listings': active_listings,
        'pending_review_listings': pending_review_listings,
        'featured_listings': featured_listings,

        # ---- Counts for the KPI cards + Boost gauge ----
        'listings_count': listings.count(),
        'approved_listings_count': active_listings.count(),
        'pending_review_count': pending_review_listings.count(),
        'featured_listings_count': featured_listings.count(),
        'free_listings_count': free_listings.count(),
        'total_views': sum((l.views_count or 0) for l in listings),

        'pending_bookings': 0,
        'title': 'My Listings ~ BnB.co.ke',
        'page_title': 'My Listings',
    }
    return render(request, 'listings/my_listings.html', context)


@login_required
def edit_listing(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id)

    if listing.user != request.user:
        messages.error(request, 'You do not have permission to edit this listing.')
        return redirect('my_bnb_listings')

    if request.method == 'POST':
        form = ListingSubmissionForm(
            request.POST,
            request.FILES,
            instance=listing,
            user=request.user
        )
        if form.is_valid():
            if request.POST.get('delete_main_image') == 'true':
                listing.main_image.delete(save=False)
                listing.main_image = None

            if request.POST.get('delete_image_2') == 'true':
                if listing.image_2:
                    listing.image_2.delete(save=False)
                listing.image_2 = None

            if request.POST.get('delete_image_3') == 'true':
                if listing.image_3:
                    listing.image_3.delete(save=False)
                listing.image_3 = None

            if request.POST.get('delete_image_4') == 'true':
                if listing.image_4:
                    listing.image_4.delete(save=False)
                listing.image_4 = None

            if request.POST.get('delete_image_5') == 'true':
                if listing.image_5:
                    listing.image_5.delete(save=False)
                listing.image_5 = None

            if request.POST.get('delete_image_6') == 'true':
                if listing.image_6:
                    listing.image_6.delete(save=False)
                listing.image_6 = None

            if request.POST.get('delete_image_7') == 'true':
                if listing.image_7:
                    listing.image_7.delete(save=False)
                listing.image_7 = None

            if request.POST.get('delete_image_8') == 'true':
                if listing.image_8:
                    listing.image_8.delete(save=False)
                listing.image_8 = None

            # ⬇️ Any edit sends the listing back to the review queue.
            # Set BEFORE form.save() so the flag is persisted.
            was_approved = listing.is_approved
            listing.is_approved = False

            form.save()

            # Notify admin that an edited listing needs re-approval.
            # (Only when it was previously live — new pending listings
            # are already in the queue from submit_listing.)
            if was_approved:
                try:
                    send_mail(
                        subject=f'Listing edited — needs re-approval: {listing.title}',
                        message=(
                            f'Host {listing.host_name} ({request.user.email}) '
                            f'edited a previously-approved listing.\n\n'
                            f'{listing.title}\n'
                            f'https://bnb.co.ke/listing/{listing.slug}/\n\n'
                            f'The listing has been set to is_approved=False '
                            f'and is awaiting manual review.'
                        ),
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=['booking.bnb.co.ke@gmail.com'],
                        fail_silently=True,
                    )
                except Exception:
                    logger.exception(
                        f'Failed to send re-approval email for listing {listing.id}'
                    )

                messages.success(
                    request,
                    'Listing updated successfully! Because you edited a live '
                    'listing, it has been sent back for review and will be '
                    're-approved within 24 hours.'
                )
            else:
                messages.success(
                    request,
                    'Listing updated successfully! It is still awaiting review '
                    'and will be approved within 24 hours.'
                )

            return redirect('my_bnb_listings')
    else:
        form = ListingSubmissionForm(instance=listing, user=request.user)

    image_fields = [
        (form['image_2'], 'Photo 2'),
        (form['image_3'], 'Photo 3'),
        (form['image_4'], 'Photo 4'),
        (form['image_5'], 'Photo 5'),
        (form['image_6'], 'Photo 6'),
        (form['image_7'], 'Photo 7'),
        (form['image_8'], 'Photo 8'),
    ]

    context = {
        'form': form,
        'listing': listing,
        'image_fields': image_fields,
        'title': f'Edit {listing.title} ~ BnB.co.ke',
        'page_title': 'Edit Listing',
    }
    return render(request, 'listings/edit_listing.html', context)


@login_required
def delete_listing(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id)

    if listing.user != request.user:
        messages.error(request, 'You do not have permission to delete this listing.')
        return redirect('my_bnb_listings')

    if request.method == 'POST':
        listing.delete()
        messages.success(request, 'Listing deleted successfully!')
        return redirect('my_bnb_listings')

    context = {
        'listing': listing,
        'title': f'Delete {listing.title} ~ BnB.co.ke',
        'page_title': 'Delete Listing',
    }
    return render(request, 'listings/delete_listing.html', context)


def listing_detail(request, slug):
    """
    Display individual listing detail page.
    Handles both GET (render + booking form) and POST (process booking
    submitted from the in-page progressive sheet).

    On successful booking → redirects back to the detail page with a
    success message (top banner).
    On validation error  → re-renders the page with the bound form so the
                           sheet auto-reopens on the correct step with errors.
    """
    listing = get_object_or_404(Listing, slug=slug, is_approved=True)

    # ============================================================
    # BOOKING FORM SUBMISSION (from the in-page sheet)
    # ============================================================
    booking_form = None
    if request.method == 'POST':
        booking_form = BookingForm(
            request.POST,
            listing=listing,
            user=request.user if request.user.is_authenticated else None,
        )

        if booking_form.is_valid():
            booking = booking_form.save(commit=False)
            booking.listing = listing
            if request.user.is_authenticated:
                booking.user = request.user

            # ---- Compute + persist stay totals ----
            nights = (booking.check_out - booking.check_in).days
            price_per_night = listing.price_per_night or listing.price or 0

            booking.number_of_nights = nights
            booking.price_at_inquiry = price_per_night
            booking.total_price = nights * price_per_night
            booking.save()

            # ---- Emails ----
            try:
                base_context = {
                    'booking': booking,
                    'listing': listing,
                    'booking_ref': f"BK{booking.id:06d}",
                    'guest_name': booking.guest_name,
                    'guest_email': booking.guest_email,
                    'guest_phone': booking.guest_phone,
                    'message': booking.message,
                    'check_in': booking.check_in,
                    'check_out': booking.check_out,
                    'number_of_nights': booking.number_of_nights,
                    'number_of_guests': booking.number_of_guests,
                    'price_per_night': f"{price_per_night:,.2f}",
                    'total_price': f"{booking.total_price:,.2f}",
                    'site_url': getattr(settings, 'SITE_URL', 'https://bnb.co.ke'),
                }

                subject = f'Booking Confirmation - {booking.inquiry_ref}'

                guest_html = render_to_string(
                    'emails/booking_confirmation.html', base_context
                )
                guest_plain = strip_tags(guest_html)

                guest_recipients = [booking.guest_email, 'booking.bnb.co.ke@gmail.com']
                seen = set()
                guest_recipients = [
                    e for e in guest_recipients
                    if e and not (e in seen or seen.add(e))
                ]

                send_mail(
                    subject=subject,
                    message=guest_plain,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=guest_recipients,
                    html_message=guest_html,
                    fail_silently=False,
                )
                logger.info(
                    f"Guest confirmation sent to {guest_recipients} "
                    f"for booking {booking.id}"
                )

                if listing.host_email and listing.host_email not in guest_recipients:
                    host_html = render_to_string(
                        'emails/booking_host_notification.html', base_context
                    )
                    host_plain = strip_tags(host_html)
                    send_mail(
                        subject=f'New Booking Request - {booking.inquiry_ref}',
                        message=host_plain,
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=[listing.host_email],
                        html_message=host_html,
                        fail_silently=False,
                    )
                    logger.info(
                        f"Host notification sent to {listing.host_email} "
                        f"for booking {booking.id}"
                    )

            except Exception as e:
                import traceback
                traceback.print_exc()
                logger.error(
                    f"Failed to send booking emails for booking {booking.id}: {e}",
                    exc_info=True,
                )
                messages.warning(
                    request,
                    'Your booking was saved, but we could not send the '
                    'confirmation email. Please contact support if you do not '
                    'receive it.',
                )

            messages.success(
                request,
                f"🎉 Your booking has been confirmed! "
                f"Reference: {booking.inquiry_ref}. "
                f"The host will contact you on {booking.guest_phone} "
                f"or {booking.guest_email}."
            )
            return redirect('listing_detail', slug=listing.slug)

        # If invalid → fall through and re-render with bound form
        # (errors shown in the sheet, which auto-reopens on the correct step)
    else:
        booking_form = BookingForm(
            initial={'listing_id': listing.id},
            listing=listing,
            user=request.user if request.user.is_authenticated else None,
        )

    # ============================================================
    # VIEWS COUNT (GET only — don't count POST form submissions)
    # ============================================================
    if request.method == 'GET':
        Listing.objects.filter(pk=listing.pk).update(
            views_count=F('views_count') + 1
        )
        listing.refresh_from_db(fields=['views_count'])

    is_owner = request.user.is_authenticated and listing.user == request.user

    # ============================================================
    # OG / SEO CONTEXT
    # ============================================================
    share_image_url = None
    if listing.main_image:
        share_image_url = request.build_absolute_uri(listing.main_image.url)
    else:
        images = listing.all_images
        if images:
            share_image_url = request.build_absolute_uri(images[0].url)

    if not share_image_url:
        share_image_url = request.build_absolute_uri(static('images/open.jpg'))

    if listing.description:
        clean_desc = ' '.join(listing.description.split())
        if len(clean_desc) > 155:
            clean_desc = clean_desc[:152].rstrip() + '...'
    else:
        clean_desc = (
            f'{listing.get_property_type_display()} in '
            f'{listing.get_location_display()} — {listing.specific_location}'
        )

    share_url = request.build_absolute_uri(
        reverse('listing_detail', kwargs={'slug': listing.slug})
    )

    context = {
        'listing': listing,
        'booking_form': booking_form,   # ← NEW: passed into the sheet
        'is_owner': is_owner,
        'title': f'BnB {listing.title}',
        'page_title': f'BnB {listing.title}',
        'meta_description': (
            f'Book BnB/Airbnb {listing.title} in {listing.get_location_display()}. '
            f'{listing.guests} guests, {listing.bedrooms} bedrooms, '
            f'KES {listing.price_per_night}/night.'
        ),
        'share_title': listing.title,
        'share_description': clean_desc,
        'share_image_url': share_image_url,
        'share_url': share_url,
    }
    return render(request, 'listings/listing_detail.html', context)


# ============================================================================
# bnb.co.ke INVEST
# ============================================================================

INVEST_TIERS = {
    'starter': {
        'name': 'Starter Unit',
        'setup_fee': Decimal('250000'),
        'monthly_estimate': Decimal('25000'),
        'description': 'Furnished apartments',
    },
    'growth': {
        'name': 'Growth Unit',
        'setup_fee': Decimal('450000'),
        'monthly_estimate': Decimal('45000'),
        'description': 'Furnished apartments',
    },
    'premium': {
        'name': 'Premium Unit',
        'setup_fee': Decimal('750000'),
        'monthly_estimate': Decimal('75000'),
        'description': 'Furnished apartments',
    },
    'Luxury': {
        'name': 'luxury Unit',
        'setup_fee': Decimal('1500000'),
        'monthly_estimate': Decimal('150000'),
        'description': 'furnished apartments',
    },
}

INVEST_LOCATIONS = ['Kilimani', 'Kileleshwa', 'Westlands']


def invest_landing(request):
    ADVISORY_PACKAGES = {
        'starter': {
            'name': 'Starter Advisory',
            'fee': 0,
            'fee_label': 'Free intro call',
            'description': (
                'A 30-minute call to understand your goals, budget, and preferred '
                'locations. We outline the realistic yield range for your capital.'
            ),
            'monthly_estimate': None,
            'features': [
                'Goal & budget assessment',
                'Location yield snapshot',
                'Honest risk & seasonality briefing',
                'Next-step roadmap',
            ],
        },
        'investor': {
            'name': 'Investor Advisory',
            'fee': 5000,
            'fee_label': 'One-time engagement fee',
            'description': (
                'Full due-diligence support: shortlisting vetted buildings, '
                'yield modelling per unit, operator vetting, and negotiation support.'
            ),
            'monthly_estimate': None,
            'features': [
                '3–5 vetted unit shortlist',
                'Per-unit yield & occupancy model',
                'Operator / manager vetting',
                'Negotiation & documentation support',
                'Furnishing budget guidance',
            ],
        },
        'portfolio': {
            'name': 'Portfolio Advisory',
            'fee': 75000,
            'fee_label': 'One-time engagement fee',
            'description': (
                'For investors deploying KES 5M+. Multi-unit strategy, operator '
                'selection, brand alignment, and ongoing quarterly reviews.'
            ),
            'monthly_estimate': None,
            'features': [
                'Multi-unit portfolio strategy',
                'Operator RFP & selection',
                'Brand & listing positioning',
                'Quarterly performance reviews',
                'Exit & refinancing guidance',
            ],
        },
    }

    INVEST_LOCATIONS = [
        'Kilimani', 'Kileleshwa', 'Westlands', 'Karen', 'Lavington',
        'Parklands', 'Runda', 'Muthaiga', 'Diani', 'Nyali',
        'Nanyuki', 'Naivasha', 'Maasai Mara', 'Watamu',
    ]

    context = {
        'advisory_packages': ADVISORY_PACKAGES,
        'invest_locations': INVEST_LOCATIONS,
        'title': 'BnB Investment Advisory in Kenya',
        'page_title': 'bnb.co.ke Invest — Advisory',
        'meta_description': (
            'Independent advisory for investors looking to start, furnish, and operate '
            'BnB and holiday-home property in Kenya. We help you choose the right unit, '
            'operator, and strategy — you own the asset and keep the upside.'
        ),
    }
    return render(request, 'listings/invest.html', context)


def safari_landing(request):
    context = {
        'title': 'welcome Kenya Safari & travel',
        'page_title': 'welcome Kenya Safari',
        'meta_description': (
            'Curated luxury safari packages in Kenya. '
            'Stay at Mahali Mzuri, Angama Mara, and more.'
        ),
    }
    return render(request, 'listings/welcomekenya.html', context)


def bnb_faq(request):
    return render(request, 'faq/bnb_faq.html', {
        'title': 'FAQ — BnB, Holiday Homes & Staycations in Kenya',
        'meta_description': (
            'Frequently asked questions about booking BnB stays, staycations, '
            'and holiday homes on bnb.co.ke. Answers for guests and hosts in Kenya.'
        ),
    })


def terms_page(request):
    return render(request, 'legal/terms.html')