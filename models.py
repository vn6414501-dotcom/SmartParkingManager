
from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    role = models.CharField(
        max_length=20,
        choices=[
            ('Attendant', 'Attendant'),
            ('Manager', 'Manager')
        ]
    )

    def __str__(self):
        return self.user.username


class ParkingSlot(models.Model):
    slot_number = models.CharField(max_length=10, unique=True)

    slot_type = models.CharField(
        max_length=10,
        choices=[
            ('Car', 'Car'),
            ('Bike', 'Bike')
        ]
    )

    is_occupied = models.BooleanField(default=False)

    def __str__(self):
        return self.slot_number


class ParkingRecord(models.Model):
    vehicle_number = models.CharField(max_length=20)
    vehicle_type = models.CharField(max_length=10)

    slot = models.ForeignKey(
        ParkingSlot,
        on_delete=models.PROTECT
    )

    entry_time = models.DateTimeField()
    exit_time = models.DateTimeField(null=True, blank=True)
    charge = models.DecimalField(max_digits=6, decimal_places=2, default=0)

    def __str__(self):
        return self.vehicle_number
