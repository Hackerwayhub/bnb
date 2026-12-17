from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from django.utils import timezone
from django.conf import settings


class Listing(models.Model):
    # Property Types
    PROPERTY_TYPES = [
        # ═══════════════════════════════════════════
        # CATEGORY 1: BnB / STAYCATION
        # ═══════════════════════════════════════════
        ('studio_staycation', 'Studio'),
        ('one_bedroom_staycation', 'One Bedroom'),
        ('two_bedroom_staycation', 'Two Bedroom'),
        ('three_bedroom_staycation', 'Three Bedroom'),
        ('Own_compound_staycation', 'Own Compound'),
        ('hidden_gems', 'Hidden Gems / Cabins'),

        # ═══════════════════════════════════════════
        # CATEGORY 2: SAFARI LODGE / CAMP / STAY
        # ═══════════════════════════════════════════
        ('lodge', 'Safari Lodge'),
        ('lodge_suite', 'Lodge Suite'),
        ('tented_camp', 'Tented Camp'),
        ('safari_camp', 'Safari Camp'),
        ('eco_lodge', 'Eco Lodge'),
        ('boutique_lodge', 'Boutique Lodge'),
        ('banda', 'Banda / Cottage (Safari)'),

        # ═══════════════════════════════════════════
        # CATEGORY 3: HOLIDAY HOME
        # ═══════════════════════════════════════════
        ('beach_house_staycation', 'Beach House'),
        ('villa', 'Villa'),
        ('bungalow', 'Bungalow'),
        ('cottage', 'Cottage'),
        ('mansion', 'Mansion / Estate'),
        ('private_home', 'Private Home'),
    ]

    LOCATIONS = [

        ('kilimani', 'Kilimani'),
        ('westlands', 'Westlands'),

        ('kileleshwa', 'Kileleshwa'),

        ('diani', 'Diani'),

        ('nanyuki', 'Nanyuki'),

        ('naivasha', 'Naivasha'),

        ('mombasa', 'Mombasa'),

        ('eldoret', 'Eldoret'),

        ('nakuru', 'Nakuru'),




        ('waiyaki_way', 'Waiyaki way'),
        ('riverside', 'Riverside'),
        ('pangani', 'Pangani'),
        ('parklands', 'Parklands'),
        ('ngara', 'Ngara'),
        ('garden_city', 'Garden City'),
        ('roysambu', 'Roysambu'),
        ('roasters', 'Roasters'),
        ('mirema', 'Mirema'),
        ('Trm_drive', 'Trm drive'),
        ('Lumumba_drive', 'Lumumba drive'),
        ('kitisuru', 'Kitisuru'),
        ('lavington', 'Lavington'),
        ('loresho', 'Loresho'),
        ('kiambu_road', 'Kiambu Road'),
        ('thindigua', 'thindigua'),
        ('zimmerman', 'Zimmerman'),
        ('kahawa_sukari', 'Kahawa Sukari'),
        ('kahawa_wendani', 'Kahawa Wendani'),
        ('kasarani', 'Kasarani'),
        ('bypass', 'Bypass'),
        ('Membley', 'Membley'),
        ('ruiru', 'Ruiru'),
        ('kamakis', 'Kamakis'),
        ('kiambu', 'Kiambu'),
        ('thome', 'Thome'),
        ('kinoo', 'Kinoo'),
        ('muthiga', 'Muthiga'),
        ('ngong', 'Ngong'),
        ('rongai', 'Rongai'),
        ('gwakairu', 'Gwakairu'),
        ('kimbo', 'Kimbo'),
        ('k_road', 'K Road'),
        ('juja', 'Juja'),
        ('thika', 'Thika'),
        ('kahawa_west', 'Kahawa West'),
        ('kitengela', 'Kitengela'),
        ('kikuyu_road', 'Kikuyu road'),

        ('malindi', 'Malindi'),
        ('watamu', 'Watamu'),

        ('embakasi', 'Embakasi'),
        ('fedha', 'Fedha'),
        ('south_b', 'South B'),
        ('south_c', 'South C'),
        ('utawala', 'Utawala'),


            ('royal_suburbs_roysambu', 'Royal Suburbs by TSAVO (Roysambu)'),
            ('royal_city_roysambu', 'Royal City by TSAVO (Roysambu)'),
            ('royal_suburbs_5_roysambu', 'Royal Suburbs 5 (Roysambu)'),
            ('tsavo_sunset_thindigua', 'TSAVO Sunset / Sunset 2 (Kiambu Road)'),
            ('tsavo_stanley_kiambu', 'TSAVO Stanley (Kiambu Town)'),
            ('tsavo_fedha_embakasi', 'TSAVO Fedha (Embakasi)'),
            ('90_degrees_embakasi', '90 Degrees by TSAVO (Embakasi)'),
            ('tsavo_skywalk_ngong_road', 'TSAVO Skywalk (Ngong Road)'),
            ('tsavo_court_ngong_road', 'Tsavo Court Apartments (Ngong Road)'),
            ('coral_bells_kiambu_road', 'Coral Bells by TSAVO (Kiambu Road)'),
            ('tsavo_sentinel_rongai', 'TSAVO Sentinel (Ongata Rongai)'),
            ('laiser_place_rongai', 'Laiser Place by TSAVO (Ongata Rongai)'),
            ('tsavo_gardens_south_c', 'Tsavo Gardens Apartments (South C)'),
            ('tsavo_elite_westlands', 'TSAVO Elite (Westlands/Ngara)'),
            ('tsavo_delight_nairobi', 'TSAVO Delight (Oloitoktok Road)'),
            ('tsavo_premier_nairobi', 'TSAVO Premier (Nairobi)'),
            ('tsavo_divine_nairobi', 'TSAVO Divine (Nairobi)'),
            ('tsavo_rising_dagoretti', 'TSAVO Rising (Dagoretti)'),
            ('tsavo_step_up_nairobi', 'TSAVO Step-up (Nairobi)'),
            ('tsavo_elevate_waiyaki_way', 'TSAVO Elevate (Waiyaki Way)'),
            ('tsavo_heights_nairobi', 'Tsavo Heights (Nairobi)'),
            ('tsavo_pioneer_eldoret', 'Tsavo Pioneer (Eldoret)'),

        ('ngong_road', 'Ngong road'),
        ('homeland', 'Homeland'),
        ('hurlingham', 'Hurlingham'),
        ('kabete', 'Kabete'),
        ('karen', 'Karen'),
        ('milimani', 'Milimani'),
        ('muthaiga', 'Muthaiga'),
        ('nairobi_west', 'Nairobi West'),
        ('ongata_rongai', 'Ongata Rongai'),
        ('ruaka', 'Ruaka'),
        ('ruaraka', 'Ruaraka'),
        ('runda', 'Runda'),
        ('saika', 'Saika'),
        ('syokimau', 'Syokimau'),
        ('upper_hill', 'Upper Hill'),
        ('nyali', 'Nyali'),
        ('mtwapa', 'Mtwapa'),
        ('kisumu', 'Kisumu'),
        ('machakos', 'Machakos'),
        ('meru_town', 'Meru Town'),

        ('nyeri_town', 'Nyeri Town'),
        ('limuru', 'Limuru'),
        ('kilifi_town', 'Kilifi Town'),
        ('Kenya', 'Kenya'),
    ]

    LISTING_TYPE_CHOICES = [
        ('free', 'Free Listing'),
        ('featured', 'Featured Listing'),
    ]

    TRANSACTION_TYPE_CHOICES = [

        ('shortlet', 'Bnb / staycation'),
        ('safari_stay', 'Safari Lodge / Camp / Stay'),
        ('holiday_home', 'Holiday Home'),
    ]

    PROPERTY_CONDITION_CHOICES = [
        ('new', 'New Construction'),
        ('excellent', 'Excellent'),
        ('good', 'Good'),
        ('fair', 'Fair'),
        ('renovated', 'Recently Renovated'),
        ('under_construction', 'Under Construction'),
    ]

    FURNISHING_CHOICES = [
        ('unfurnished', 'Unfurnished'),
        ('semi_furnished', 'Semi-Furnished'),
        ('fully_furnished', 'Fully Furnished'),
    ]

    # Property Details
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    property_type = models.CharField(max_length=50, choices=PROPERTY_TYPES)
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPE_CHOICES, default='shortlet')
    location = models.CharField(max_length=100, choices=LOCATIONS)
    specific_location = models.CharField(max_length=200, help_text="Specific area/estate")
    address = models.CharField(max_length=300, blank=True, null=True, help_text="Full address (optional)")

    # Contact Information
    host_name = models.CharField(max_length=100)
    host_email = models.EmailField(max_length=255, blank=True, null=True)

    phone_validator = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="Phone number must be entered in the format: '+254712345678'"
    )

    host_phone = models.CharField(max_length=15, validators=[phone_validator])
    host_whatsapp = models.CharField(max_length=15, validators=[phone_validator])

    # Default admin contact
    admin_contact = models.CharField(
        max_length=15,
        default='+254798246467',
        validators=[phone_validator],
        help_text="Default admin contact number"
    )

    # Listing Type & Pricing
    listing_type = models.CharField(
        max_length=20,
        choices=LISTING_TYPE_CHOICES,
        default='free',
        verbose_name="Listing Type"
    )

    featured_payment_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=1000.00,
        verbose_name="Featured Payment Amount"
    )

    # REAL ESTATE SPECIFIC FIELDS
    # Size
    land_size = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Land size (in acres or sq meters)"
    )
    land_size_unit = models.CharField(
        max_length=20,
        choices=[
            ('sqm', 'Square Meters'),
            ('acres', 'Acres'),
            ('sqft', 'Square Feet'),
        ],
        default='sqm',
        blank=True,
        null=True
    )

    floor_area = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Floor area / built-up area (in sq meters)"
    )

    # Property Features
    guests = models.PositiveIntegerField(default=1)
    bedrooms = models.PositiveIntegerField(default=1)
    beds = models.PositiveIntegerField(default=1)
    bathrooms = models.PositiveIntegerField(default=1)
    en_suites = models.PositiveIntegerField(default=0, blank=True, null=True, help_text="Number of en-suite bathrooms")

    # Additional rooms
    living_rooms = models.PositiveIntegerField(default=1, blank=True, null=True)
    dining_rooms = models.PositiveIntegerField(default=1, blank=True, null=True)
    kitchens = models.PositiveIntegerField(default=1, blank=True, null=True)
    servant_quarters = models.BooleanField(default=False)
    store_rooms = models.BooleanField(default=False)

    # Floors
    total_floors = models.PositiveIntegerField(default=1, blank=True, null=True, help_text="Total floors in building")
    floor_number = models.PositiveIntegerField(default=1, blank=True, null=True,
                                               help_text="Floor number (for apartments)")

    # Property condition
    year_built = models.PositiveIntegerField(blank=True, null=True, help_text="Year property was built")
    condition = models.CharField(max_length=20, choices=PROPERTY_CONDITION_CHOICES, default='good', blank=True,
                                 null=True)
    furnishing = models.CharField(max_length=20, choices=FURNISHING_CHOICES, default='furnished', blank=True,
                                  null=True)

    # Parking
    parking_spots = models.PositiveIntegerField(default=0, blank=True, null=True, help_text="Number of parking spots")
    covered_parking = models.BooleanField(default=False)
    visitor_parking = models.BooleanField(default=False)

    # EXPANDED AMENITIES
    # Basic
    wifi = models.BooleanField(default=False)
    parking = models.BooleanField(default=False)
    kitchen = models.BooleanField(default=False)

    # Fitness & Wellness
    gym = models.BooleanField(default=False)
    pool = models.BooleanField(default=False)
    spa = models.BooleanField(default=False)
    sauna = models.BooleanField(default=False)
    steam_room = models.BooleanField(default=False)

    # Climate Control
    ac = models.BooleanField(default=False)
    heating = models.BooleanField(default=False)
    ceiling_fans = models.BooleanField(default=False)
    fireplace = models.BooleanField(default=False)

    # Entertainment
    tv = models.BooleanField(default=False)
    sound_system = models.BooleanField(default=False)
    home_theater = models.BooleanField(default=False)

    # Outdoor
    balcony = models.BooleanField(default=False)
    terrace = models.BooleanField(default=False)
    garden = models.BooleanField(default=False)
    roof_terrace = models.BooleanField(default=False)
    bbq_area = models.BooleanField(default=False)
    outdoor_shower = models.BooleanField(default=False)

    # Security
    cctv = models.BooleanField(default=False)
    security_guards = models.BooleanField(default=False)
    electric_fence = models.BooleanField(default=False)
    secure_compound = models.BooleanField(default=False)
    alarm_system = models.BooleanField(default=False)  # This replaced 'lyft'

    # Utilities
    generator = models.BooleanField(default=False)
    solar_panels = models.BooleanField(default=False)
    water_tank = models.BooleanField(default=False)
    borehole = models.BooleanField(default=False)
    backup_water = models.BooleanField(default=False)
    internet_fiber = models.BooleanField(default=False)

    # Building Amenities
    elevator = models.BooleanField(default=False, help_text="Lift/Elevator")
    wheelchair_accessible = models.BooleanField(default=False)
    reception = models.BooleanField(default=False)
    lobby = models.BooleanField(default=False)
    concierge = models.BooleanField(default=False)
    laundry_room = models.BooleanField(default=False)
    play_area = models.BooleanField(default=False, help_text="Children's play area")
    pet_friendly = models.BooleanField(default=False)

    # Staff
    house_staff = models.BooleanField(default=False, help_text="Includes house help/gardener")
    askari = models.BooleanField(default=False, help_text="Watchman/Security guard included")
    caretaker = models.BooleanField(default=False)

    # Pricing
    price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Price (KES)"
    )
    price_per_night = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        default=None
    )
    price_per_month = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        blank=True,
        null=True,
        default=None
    )
    price_per_sqm = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True
    )

    # Additional costs
    service_charge = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Monthly service charge (KES)"
    )
    deposit_required = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True
    )
    utilities_included = models.BooleanField(default=False, help_text="Are utilities included in rent?")

    # For sale only
    title_deed = models.BooleanField(default=False, help_text="Title deed available")
    loan_available = models.BooleanField(default=False, help_text="Financing/Loan available")

    # Images
    main_image = models.ImageField(upload_to='listings/main/')
    image_2 = models.ImageField(upload_to='listings/extra/', blank=True, null=True)
    image_3 = models.ImageField(upload_to='listings/extra/', blank=True, null=True)
    image_4 = models.ImageField(upload_to='listings/extra/', blank=True, null=True)
    image_5 = models.ImageField(upload_to='listings/extra/', blank=True, null=True)
    image_6 = models.ImageField(upload_to='listings/extra/', blank=True, null=True)
    image_7 = models.ImageField(upload_to='listings/extra/', blank=True, null=True)
    image_8 = models.ImageField(upload_to='listings/extra/', blank=True, null=True)

    # Virtual Tour
    virtual_tour_url = models.URLField(blank=True, null=True, help_text="Link to 3D tour/video walkthrough")
    youtube_video_id = models.CharField(max_length=50, blank=True, null=True, help_text="YouTube video ID")

    # Map & Location
    latitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    whatsapp_group_link = models.URLField(blank=True, null=True, help_text="Link to WhatsApp group for inquiries")

    # Status & Dates
    is_approved = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False, help_text="Property has been physically verified")
    views_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Available dates
    available_from = models.DateField(blank=True, null=True)
    available_to = models.DateField(blank=True, null=True)
    minimum_stay = models.PositiveIntegerField(default=1, blank=True, null=True,
                                               help_text="Minimum number of nights/days")
    maximum_stay = models.PositiveIntegerField(default=365, blank=True, null=True,
                                               help_text="Maximum number of nights/days")

    # User relationship
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='user_listings',
        verbose_name='Property Owner',
        null=True,
        blank=True
    )

    # Meta
    slug = models.SlugField(unique=True, blank=True)

    def __str__(self):
        listing_type_display = "Featured" if self.is_featured else "Free"
        return f"[{listing_type_display}] {self.title} - {self.location}"

    def save(self, *args, **kwargs):
        # Automatically set is_featured based on listing_type
        self.is_featured = (self.listing_type == 'featured')

        # Auto-fill host_email from user if not set
        if self.user and not self.host_email:
            self.host_email = self.user.email

        # Auto-fill host_name from user if not set
        if self.user and not self.host_name:
            full_name = f"{self.user.first_name} {self.user.last_name}".strip()
            self.host_name = full_name if full_name else self.user.username

        # Set price_per_night or price_per_month based on transaction_type
        if self.transaction_type == 'shortlet' and self.price and not self.price_per_night:
            self.price_per_night = self.price
        elif self.transaction_type == 'rent' and self.price and not self.price_per_month:
            self.price_per_month = self.price
        elif self.transaction_type == 'sale' and self.price and not self.price:
            self.price = self.price

        if not self.slug:
            from django.utils.text import slugify
            import uuid
            self.slug = slugify(f"{self.title}-{uuid.uuid4().hex[:8]}")
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('listing_detail', kwargs={'slug': self.slug})

    def whatsapp_link(self):
        return f"https://wa.me/{self.host_whatsapp.replace('+', '')}"

    def call_link(self):
        return f"tel:{self.host_phone}"

    def admin_whatsapp_link(self):
        """WhatsApp link with admin number, booking message, and hidden masked host code"""
        message = f"Hello bnb.co.ke! I'd like to make reservation for  this property:\n"
        message += f"Property: {self.title}\n"
        message += f"Location: {self.get_location_display()} - {self.specific_location}\n"
        message += f"Host: {self.host_name}\n"

        if self.transaction_type == 'shortlet' and self.price_per_night:
            message += f"Price: KSh {self.price_per_night}/night\n"
        elif self.transaction_type == 'rent' and self.price_per_month:
            message += f"Price: KSh {self.price_per_month}/month\n"
        elif self.price:
            message += f"Price: KSh {self.price}\n"

        message += f"Property Type: {self.get_property_type_display()}\n"

        # Add the listing URL
        domain = "bnb.co.ke"
        listing_url = f"https://{domain}/listing/{self.slug}/"
        message += f"\nView Property: {listing_url}\n"

        # ============================================================
        # MASKED HOST CONTACT CODE (Ticket Reference Style)
        # ============================================================
        import uuid

        # 1. Clean the host number
        host_num = str(self.host_phone).replace('+', '').replace(' ', '')
        if host_num.startswith('254'):
            host_num = host_num[3:]
        elif host_num.startswith('0'):
            host_num = host_num[1:]

        # 2. Format the number into groups (e.g., 712345678 -> 712-345-678)
        if len(host_num) >= 9:
            formatted_num = f"{host_num[:3]}-{host_num[3:6]}-{host_num[6:]}"
        else:
            formatted_num = host_num

        # 3. Generate a consistent 4-character hex code based on the listing ID
        # (uuid5 uses the namespace and ID to always generate the same hash)
        hex_suffix = uuid.uuid5(uuid.NAMESPACE_DNS, str(self.id)).hex[:4].upper()

        # 4. Append the masked reference block
        message += f"\n\nRef ID: BNB-{formatted_num}-{hex_suffix}"

        # URL Encode the message
        import urllib.parse
        encoded_message = urllib.parse.quote(message)

        return f"https://wa.me/{self.admin_contact.replace('+', '')}?text={encoded_message}"

    def admin_call_link(self):
        """Direct call link to admin number"""
        return f"tel:{self.admin_contact}"

    @property
    def all_images(self):
        """Get all images for this listing as a list"""
        images = []
        if self.main_image:
            images.append(self.main_image)
        if self.image_2:
            images.append(self.image_2)
        if self.image_3:
            images.append(self.image_3)
        if self.image_4:
            images.append(self.image_4)
        if self.image_5:
            images.append(self.image_5)
        if self.image_6:
            images.append(self.image_6)
        if self.image_7:
            images.append(self.image_7)
        if self.image_8:
            images.append(self.image_8)
        return images

    @property
    def image_count(self):
        """Get the total number of images for this listing"""
        count = 0
        if self.main_image:
            count += 1
        if self.image_2:
            count += 1
        if self.image_3:
            count += 1
        if self.image_4:
            count += 1
        if self.image_5:
            count += 1
        if self.image_6:
            count += 1
        if self.image_7:
            count += 1
        if self.image_8:
            count += 1
        return count

    @property
    def has_multiple_images(self):
        """Check if listing has more than one image"""
        return self.image_count > 1

    @property
    def listing_type_display(self):
        """Get formatted listing type"""
        return "Featured" if self.listing_type == 'featured' else "Free"

    @property
    def is_paid_featured(self):
        """Check if this is a paid featured listing"""
        return self.listing_type == 'featured'

    @property
    def featured_price_display(self):
        """Display formatted featured price"""
        return f"KES {self.featured_payment_amount:,.2f}"

    @property
    def formatted_price(self):
        """Get formatted price based on transaction type"""
        if self.transaction_type == 'shortlet' and self.price_per_night:
            return f"KES {self.price_per_night:,.0f}/night"
        elif self.transaction_type == 'rent' and self.price_per_month:
            return f"KES {self.price_per_month:,.0f}/month"
        elif self.transaction_type == 'sale' and self.price:
            return f"KES {self.price:,.0f}"
        else:
            return "Price on request"

    class Meta:
        ordering = ['-is_featured', '-created_at']
        verbose_name = "Property Listing"
        verbose_name_plural = "Property Listings"


class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    ]

    INQUIRY_TYPE_CHOICES = [

        ('booking', 'Booking Request'),
        ('viewing', 'Schedule Viewing'),
        
    ]

    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name='bookings')
    guest_name = models.CharField(max_length=100)
    guest_email = models.EmailField()
    guest_phone = models.CharField(max_length=20)

    # ============================================================
    # NEW: Check-in and Check-out dates
    # ============================================================
    check_in = models.DateField(
        null=True,
        blank=True,
        help_text="Guest's check-in date"
    )
    check_out = models.DateField(
        null=True,
        blank=True,
        help_text="Guest's check-out date"
    )

    # NEW: Guest count (useful for bookings)
    number_of_guests = models.PositiveIntegerField(
        default=1,
        null=True,
        blank=True,
        help_text="Number of guests"
    )

    # NEW: Store calculated total price at time of inquiry
    total_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Total price for the stay"
    )

    # NEW: Number of nights (calculated)
    number_of_nights = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Number of nights for the stay"
    )

    message = models.TextField(blank=True, help_text="Guest's message or inquiry")
    inquiry_type = models.CharField(max_length=20, choices=INQUIRY_TYPE_CHOICES, default='general')

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Optional: Store the property price at time of inquiry for reference
    price_at_inquiry = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    # User relationship for booking history
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='user_bookings',
        verbose_name='Guest Account'
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Property Inquiry'
        verbose_name_plural = 'Property Inquiries'

    def __str__(self):
        return f"Inquiry #{self.id} - {self.guest_name} - {self.listing.title}"

    def save(self, *args, **kwargs):
        self.is_featured = (self.listing_type == 'featured')

        if self.user and not self.host_email:
            self.host_email = self.user.email
        if self.user and not self.host_name:
            full_name = f"{self.user.first_name} {self.user.last_name}".strip()
            self.host_name = full_name if full_name else self.user.username

        # All three categories price per night
        if self.price and not self.price_per_night:
            self.price_per_night = self.price

        if not self.slug:
            from django.utils.text import slugify
            import uuid
            self.slug = slugify(f"{self.title}-{uuid.uuid4().hex[:8]}")

        super().save(*args, **kwargs)

    @property
    def inquiry_ref(self):
        """Generate inquiry reference number"""
        return f"INQ{self.id:06d}"

    # ============================================================
    # NEW: Helper properties for display
    # ============================================================
    @property
    def formatted_check_in(self):
        """Format check-in date for display"""
        if self.check_in:
            return self.check_in.strftime('%B %d, %Y')
        return 'Not specified'

    @property
    def formatted_check_out(self):
        """Format check-out date for display"""
        if self.check_out:
            return self.check_out.strftime('%B %d, %Y')
        return 'Not specified'

    @property
    def formatted_total_price(self):
        """Format total price for display"""
        if self.total_price:
            return f"KES {self.total_price:,.2f}"
        return 'N/A'

    @property
    def has_dates(self):
        """Check if booking has check-in and check-out dates"""
        return bool(self.check_in and self.check_out)