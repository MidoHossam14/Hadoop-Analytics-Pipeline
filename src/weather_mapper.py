#!/usr/bin/env python3
"""
Mapper for processing NOAA Global Hourly weather data
Extracts temperature, humidity, wind speed, rainfall, pressure
"""
import sys
import csv
from datetime import datetime

def parse_temperature(temp_str):
    """Parse temperature from NOAA format (e.g., '+0123,1')"""
    if not temp_str or temp_str == '':
        return None
    try:
        # Remove quality code and convert to Celsius
        temp_parts = temp_str.split(',')
        if len(temp_parts) > 0:
            temp_value = temp_parts[0]
            if temp_value.startswith('+'):
                temp_value = temp_value[1:]
            return float(temp_value) / 10  # Convert to degrees Celsius
    except:
        pass
    return None

def parse_wind_speed(wind_str):
    """Parse wind speed from NOAA format"""
    if not wind_str or wind_str == '':
        return None
    try:
        wind_parts = wind_str.split(',')
        if len(wind_parts) > 0:
            return float(wind_parts[0])  # Meters per second
    except:
        pass
    return None

def parse_humidity(hum_str):
    """Parse relative humidity"""
    if not hum_str or hum_str == '':
        return None
    try:
        hum_parts = hum_str.split(',')
        if len(hum_parts) > 0:
            return float(hum_parts[0])
    except:
        pass
    return None

def parse_pressure(pressure_str):
    """Parse atmospheric pressure"""
    if not pressure_str or pressure_str == '':
        return None
    try:
        pressure_parts = pressure_str.split(',')
        if len(pressure_parts) > 0:
            return float(pressure_parts[0]) / 10  # Convert to hPa
    except:
        pass
    return None

def parse_precipitation(precip_str):
    """Parse precipitation"""
    if not precip_str or precip_str == '':
        return None
    try:
        precip_parts = precip_str.split(',')
        if len(precip_parts) > 0:
            return float(precip_parts[0])  # mm
    except:
        pass
    return None

def main():
    # Use csv reader to handle quoted fields
    reader = csv.reader(sys.stdin)
    
    for row in reader:
        if len(row) < 10:  # Skip invalid rows
            continue
            
        try:
            station_id = row[0]
            date_str = row[1]
            
            # Parse date to extract year, month, day
            date_obj = datetime.strptime(date_str, '%Y-%m-%dT%H:%M:%S')
            year = date_obj.year
            month = date_obj.month
            day = date_obj.day
            date_key = f"{year}-{month:02d}-{day:02d}"
            
            # Extract weather elements
            temperature = None
            humidity = None
            wind_speed = None
            pressure = None
            precipitation = None
            
            # Parse the report type and elements
            # The NOAA format has variable columns, so we need to search
            for field in row:
                if field.startswith('TMP,'):
                    temperature = parse_temperature(field[4:])
                elif field.startswith('AA1,'):
                    # Precipitation
                    precipitation = parse_precipitation(field[4:])
                elif field.startswith('AA2,'):
                    # Additional precipitation data
                    pass
                elif field.startswith('SLP,'):
                    # Sea level pressure
                    pressure = parse_pressure(field[4:])
                elif field.startswith('WND,'):
                    wind_speed = parse_wind_speed(field[4:])
                elif field.startswith('RH,'):
                    humidity = parse_humidity(field[3:])
            
            # Output cleaned data
            # Key: StationID-Year-Month-Day
            # Value: Temperature,Humidity,WindSpeed,Pressure,Precipitation
            if temperature is not None:
                key = f"{station_id}-{date_key}"
                values = [
                    str(temperature) if temperature is not None else 'null',
                    str(humidity) if humidity is not None else 'null',
                    str(wind_speed) if wind_speed is not None else 'null',
                    str(pressure) if pressure is not None else 'null',
                    str(precipitation) if precipitation is not None else 'null'
                ]
                
                # Emit for daily aggregation
                print(f"{key}\t{','.join(values)}")
                
                # Emit for finding highest temperature
                print(f"MAX_TEMP_{year}\t{temperature}")
                
        except Exception as e:
            # Skip rows with errors
            continue

if __name__ == "__main__":
    main()