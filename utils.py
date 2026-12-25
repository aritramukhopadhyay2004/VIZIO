from datetime import datetime, time, timedelta
from config import CONFIG as config


def get_period_from_time(time_obj):
    """
    Get period number from a time object.
    Returns None if during recess or unassigned time.
    """
    if isinstance(time_obj, str):
        time_obj = datetime.strptime(time_obj, "%H:%M").time()
    
    try:
        from database import RoutineSlot
        slots = RoutineSlot.query.order_by(RoutineSlot.period_number).all()
        if slots:
            for s in slots:
                s_start = datetime.strptime(s.start_time, "%H:%M").time()
                s_end = datetime.strptime(s.end_time, "%H:%M").time()
                if s_start <= time_obj < s_end:
                    if s.is_recess:
                        return None
                    return s.period_number
            return None
    except Exception:
        pass

    recess_start = datetime.strptime(config.RECESS_START, "%H:%M").time()
    recess_end = datetime.strptime(config.RECESS_END, "%H:%M").time()
    
    # Check if during recess
    if recess_start <= time_obj < recess_end:
        return None
    
    # Check each period
    for period_num, period_info in config.CLASS_SCHEDULE.items():
        period_start = datetime.strptime(period_info['start'], "%H:%M").time()
        period_end = datetime.strptime(period_info['end'], "%H:%M").time()
        
        if period_start <= time_obj < period_end:
            return period_num
    
    return None


def get_current_period():
    """Get current period number"""
    current_time = datetime.now().time()
    return get_period_from_time(current_time)


def get_period_time_range(period):
    """Get start and end time for a given period"""
    try:
        from database import RoutineSlot
        slot = RoutineSlot.query.filter_by(period_number=period).first()
        if slot:
            return {
                'start': slot.start_time,
                'end': slot.end_time,
                'name': slot.name
            }
    except Exception:
        pass

    if period not in config.CLASS_SCHEDULE:
        return None
    
    period_info = config.CLASS_SCHEDULE[period]
    return {
        'start': period_info['start'],
        'end': period_info['end'],
        'name': period_info['name']
    }


def format_time_hm(time_obj):
    """Format time object as HH:MM"""
    if isinstance(time_obj, str):
        return time_obj
    return time_obj.strftime("%H:%M")


def format_date(date_obj):
    """Format date as YYYY-MM-DD"""
    if isinstance(date_obj, str):
        return date_obj
    return date_obj.strftime("%Y-%m-%d")


def parse_date(date_str):
    """Parse date string (YYYY-MM-DD) to date object"""
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").date()
    except:
        return None


def get_date_range(start_date, end_date=None):
    """Get list of dates between start and end date"""
    if isinstance(start_date, str):
        start_date = parse_date(start_date)
    if end_date is None:
        end_date = start_date
    elif isinstance(end_date, str):
        end_date = parse_date(end_date)
    
    dates = []
    current = start_date
    while current <= end_date:
        dates.append(current)
        current += timedelta(days=1)
    
    return dates


def calculate_attendance_percentage(total_present, total_classes):
    """Calculate attendance percentage"""
    if total_classes == 0:
        return 0
    return round((total_present / total_classes) * 100, 2)


def get_closest_period(datetime_obj):
    """
    Given a datetime object, return the closest period number.
    If during recess, return the next period.
    """
    time_obj = datetime_obj.time()
    current_period = get_period_from_time(time_obj)
    
    if current_period is not None:
        return current_period
    
    # If during recess or between periods, find next period
    recess_start = datetime.strptime(config.RECESS_START, "%H:%M").time()
    recess_end = datetime.strptime(config.RECESS_END, "%H:%M").time()
    
    if recess_start <= time_obj < recess_end:
        return 4  # First period after recess
    
    # Before first period
    first_period_start = datetime.strptime(
        config.CLASS_SCHEDULE[1]['start'], "%H:%M"
    ).time()
    if time_obj < first_period_start:
        return 1
    
    # After last period
    return 6


def get_all_periods():
    """Get all periods with their details dynamically from database or config"""
    try:
        from database import RoutineSlot
        slots = RoutineSlot.query.filter_by(is_recess=False).order_by(RoutineSlot.period_number).all()
        if slots:
            return [{
                'number': s.period_number,
                'name': s.name,
                'start': s.start_time,
                'end': s.end_time
            } for s in slots]
    except Exception:
        pass

    periods = []
    for period_num in sorted(config.CLASS_SCHEDULE.keys()):
        period_info = config.CLASS_SCHEDULE[period_num]
        periods.append({
            'number': period_num,
            'name': period_info['name'],
            'start': period_info['start'],
            'end': period_info['end']
        })
    return periods


def is_school_day(date_obj, academic_calendar=None):
    """
    Check if a given date is a school day.
    Returns True if school day, False if holiday/weekend.
    """
    if isinstance(date_obj, str):
        date_obj = parse_date(date_obj)
    
    # Check if weekend (5=Saturday, 6=Sunday)
    if date_obj.weekday() >= 5:
        return False
    
    # Check academic calendar if provided
    if academic_calendar:
        from database import AcademicCalendar
        event = AcademicCalendar.query.filter_by(date=date_obj).first()
        if event and event.event_type == 'holiday':
            return False
    
    return True


def get_school_days_in_range(start_date, end_date=None):
    """Get list of school days (excluding weekends and holidays) in date range"""
    if isinstance(start_date, str):
        start_date = parse_date(start_date)
    if end_date is None:
        end_date = start_date
    elif isinstance(end_date, str):
        end_date = parse_date(end_date)
    
    school_days = []
    current = start_date
    while current <= end_date:
        if is_school_day(current):
            school_days.append(current)
        current += timedelta(days=1)
    
    return school_days
