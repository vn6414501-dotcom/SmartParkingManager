from django.contrib import admin
from .models import UserProfile, ParkingSlot, ParkingRecord

admin.site.register(UserProfile)
admin.site.register(ParkingSlot)
admin.site.register(ParkingRecord)