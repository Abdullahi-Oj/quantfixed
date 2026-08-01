"""
Core Infrastructure: Day Count Conventions.
"""
from abc import ABC, abstractmethod
from datetime import date


class DayCount(ABC):
    """Base class for day count fraction calculations."""
    
    @abstractmethod
    def year_fraction(self, d1: date, d2: date) -> float:
        pass

    @abstractmethod
    def day_count(self, d1: date, d2: date) -> int:
        pass


class ActActICMA(DayCount):
    """Actual/Actual ICMA (ISMA) - Standard for Govt Bonds."""
    def __init__(self, frequency: int):
        self.frequency = frequency

    def year_fraction(self, d1: date, d2: date) -> float:
        days = (d2 - d1).days
        return days / (365.25 if self.frequency == 1 else 365.0)

    def day_count(self, d1: date, d2: date) -> int:
        return (d2 - d1).days


class Act365(DayCount):
    """Actual/365 Fixed day count convention."""
    def __init__(self, frequency: int = 2):
        self.frequency = frequency

    def year_fraction(self, d1: date, d2: date) -> float:
        days = (d2 - d1).days
        return days / 365.0

    def day_count(self, d1: date, d2: date) -> int:
        return (d2 - d1).days


class Thirty360(DayCount):
    """30/360 US Corporate - Standard for Corp Bonds."""
    def year_fraction(self, d1: date, d2: date) -> float:
        return self.day_count(d1, d2) / 360.0

    def day_count(self, d1: date, d2: date) -> int:
        y1, m1, day1 = d1.year, d1.month, d1.day
        y2, m2, day2 = d2.year, d2.month, d2.day
        
        if day1 == 31:
            day1 = 30
        if day2 == 31 and day1 >= 30:
            day2 = 30
            
        return 360 * (y2 - y1) + 30 * (m2 - m1) + (day2 - day1)


def get_day_count(convention: str, frequency: int = 2) -> DayCount:
    """Factory for Day Count conventions."""
    convention_upper = convention.upper()
    
    if convention_upper in ["ACT/ACT", "ACT/ACT ICMA"]:
        return ActActICMA(frequency)
    elif convention_upper in ["30/360", "30E/360"]:
        return Thirty360()
    elif convention_upper in ["ACT/365", "ACTUAL/365", "ACT/365 FIXED"]:
        return Act365(frequency)
    
    raise ValueError(f"Unsupported day count convention: {convention}")