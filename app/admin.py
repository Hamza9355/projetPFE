from django.contrib import admin

from .models import Appointment, Listing, MemberProfile, NewsItem


@admin.register(MemberProfile)
class MemberProfileAdmin(admin.ModelAdmin):
    list_display = ("company", "user", "city", "sector", "payment_status", "created_at")
    list_filter = ("payment_status", "city", "sector")
    search_fields = ("company", "user__email", "user__first_name", "user__last_name")


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("name", "company", "date", "slot", "status", "email")
    list_filter = ("status", "date")
    search_fields = ("name", "company", "email", "subject")


@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "member", "city", "is_published", "created_at")
    list_filter = ("category", "is_published", "city")
    search_fields = ("title", "description", "member__company")


@admin.register(NewsItem)
class NewsItemAdmin(admin.ModelAdmin):
    list_display = ("title", "source", "published_at", "is_relevant", "is_published")
    list_filter = ("source", "is_relevant", "is_published")
    search_fields = ("title", "summary")
