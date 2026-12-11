from django.contrib import admin
from django.http import FileResponse
from django.shortcuts import get_object_or_404
from django.urls import path, reverse
from django.utils.html import format_html

from listings.models import GlassListing

from .models import Donation, DonationPartner, PrescriptionProof, Report, Review


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ['listing_id', 'reporter', 'reason', 'resolved']
    list_filter = ['resolved']
    actions = ['resolve', 'hide', 'unhide']

    @admin.action(description='Mark resolved')
    def resolve(self, request, queryset):
        queryset.update(resolved=True)

    def _set_hidden(self, queryset, value):
        for report in queryset:
            report.listing.is_hidden = value
            report.listing.save(update_fields=['is_hidden'])
        queryset.update(resolved=True)

    @admin.action(description='Hide the listing')
    def hide(self, request, queryset):
        self._set_hidden(queryset, True)

    @admin.action(description='Show the listing again')
    def unhide(self, request, queryset):
        self._set_hidden(queryset, False)


@admin.register(PrescriptionProof)
class ProofAdmin(admin.ModelAdmin):
    list_display = ['listing_id', 'status', 'view']
    list_editable = ['status']
    exclude = ['image']

    def view(self, obj):
        return format_html('<a href="{}">View proof</a>', reverse('admin:proof_file', args=[obj.pk]))

    def get_urls(self):
        file_url = path('<int:pk>/file/', self.admin_site.admin_view(self.file), name='proof_file')
        return [file_url, *super().get_urls()]

    def file(self, request, pk):
        proof = get_object_or_404(PrescriptionProof, pk=pk)
        if not self.has_view_permission(request, proof):
            return self.admin_site.login(request)
        return FileResponse(proof.image.open('rb'))


admin.site.register(Review)


admin.site.register(DonationPartner)


@admin.register(Donation)
class DonationAdmin(admin.ModelAdmin):
    list_display = ['listing_id', 'partner', 'status']
    list_filter = ['status']

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        # a cancelled pledge goes back on the marketplace
        status = 'available' if obj.status == 'cancelled' else 'donated'
        GlassListing.objects.filter(pk=obj.listing_id).update(status=status)
