
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from math import ceil

from .models import ParkingSlot, ParkingRecord


# USER LOGIN
def user_login(request):

    if request.session.get('blocked'):
        return render(request, 'parking/login.html', {
            'error': 'Login blocked after 3 wrong attempts.'
        })

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            request.session['attempts'] = 0
            login(request, user)
            return redirect('dashboard')

        attempts = request.session.get('attempts', 0) + 1
        request.session['attempts'] = attempts

        if attempts >= 3:
            request.session['blocked'] = True
            error = 'Login blocked after 3 wrong attempts.'
        else:
            error = f'Wrong password. Attempts left: {3 - attempts}'

        return render(request, 'parking/login.html', {
            'error': error
        })

    return render(request, 'parking/login.html')


# DASHBOARD
@login_required
def dashboard(request):
    return render(request, 'parking/dashboard.html')


# LOGOUT
def user_logout(request):
    logout(request)
    return redirect('login')


# PARKING SLOT LIST
@login_required
def slot_list(request):

    slots = ParkingSlot.objects.all()

    total_slots = slots.count()
    occupied_slots = slots.filter(is_occupied=True).count()
    free_slots = total_slots - occupied_slots

    return render(request, 'parking/slots.html', {
        'slots': slots,
        'total_slots': total_slots,
        'occupied_slots': occupied_slots,
        'free_slots': free_slots
    })


# VEHICLE ENTRY
@login_required
def vehicle_entry(request):

    if request.method == 'POST':

        vehicle_number = request.POST.get('vehicle_number', '').strip().upper()
        vehicle_type = request.POST.get('vehicle_type')

        if ParkingRecord.objects.filter(
            vehicle_number=vehicle_number,
            exit_time__isnull=True
        ).exists():

            return render(request, 'parking/entry.html', {
                'error': 'This vehicle is already parked!'
            })

        slot = ParkingSlot.objects.filter(
            slot_type=vehicle_type,
            is_occupied=False
        ).order_by('slot_number').first()

        if slot is None:
            return render(request, 'parking/entry.html', {
                'error': 'No parking slot available!'
            })

        entry_time = timezone.now()

        record = ParkingRecord.objects.create(
            vehicle_number=vehicle_number,
            vehicle_type=vehicle_type,
            slot=slot,
            entry_time=entry_time
        )

        slot.is_occupied = True
        slot.save()

        return render(request, 'parking/entry.html', {
            'success': True,
            'vehicle': vehicle_number,
            'slot': slot.slot_number,
            'entry_time': record.entry_time
        })

    return render(request, 'parking/entry.html')


# VEHICLE EXIT
@login_required
def vehicle_exit(request):

    if request.method == 'POST':

        vehicle_number = request.POST.get('vehicle_number', '').strip().upper()

        record = ParkingRecord.objects.filter(
            vehicle_number=vehicle_number,
            exit_time__isnull=True
        ).first()

        if record is None:
            return render(request, 'parking/exit.html', {
                'error': 'Vehicle not found! Please check the vehicle number.'
            })

        # Automatically record exit time
        exit_time = timezone.now()

        # Calculate parking duration
        seconds = (exit_time - record.entry_time).total_seconds()
        hours = max(1, ceil(seconds / 3600))

        # Calculate parking fee
        fee = min(100, 20 + (hours - 1) * 10)

        # Save exit details
        record.exit_time = exit_time
        record.charge = fee
        record.save()

        # Free the parking slot
        slot = record.slot
        slot.is_occupied = False
        slot.save()

        return render(request, 'parking/exit.html', {
            'success': True,
            'vehicle': vehicle_number,
            'slot': slot.slot_number,
            'entry_time': record.entry_time,
            'exit_time': record.exit_time,
            'hours': hours,
            'fee': record.charge
        })

    return render(request, 'parking/exit.html')


# PARKING REPORT
@login_required
def parking_report(request):

    records = ParkingRecord.objects.all().order_by('-entry_time')

    return render(request, 'parking/report.html', {
        'records': records
    })
