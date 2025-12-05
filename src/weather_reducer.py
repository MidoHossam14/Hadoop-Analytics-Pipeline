#!/usr/bin/env python3
"""
Reducer for processing weather data and computing statistics
"""
import sys
from collections import defaultdict
import statistics

class WeatherStats:
    def __init__(self):
        self.temperatures = []
        self.humidities = []
        self.wind_speeds = []
        self.pressures = []
        self.precipitations = []
        
    def add_observation(self, temp, humidity, wind, pressure, precip):
        if temp != 'null':
            self.temperatures.append(float(temp))
        if humidity != 'null':
            self.humidities.append(float(humidity))
        if wind != 'null':
            self.wind_speeds.append(float(wind))
        if pressure != 'null':
            self.pressures.append(float(pressure))
        if precip != 'null':
            self.precipitations.append(float(precip))
    
    def get_stats(self):
        stats = {}
        
        # Temperature statistics
        if self.temperatures:
            stats['avg_temp'] = statistics.mean(self.temperatures)
            stats['max_temp'] = max(self.temperatures)
            stats['min_temp'] = min(self.temperatures)
            stats['temp_std'] = statistics.stdev(self.temperatures) if len(self.temperatures) > 1 else 0
            stats['temp_count'] = len(self.temperatures)
        
        # Humidity statistics
        if self.humidities:
            stats['avg_humidity'] = statistics.mean(self.humidities)
            stats['max_humidity'] = max(self.humidities)
            stats['min_humidity'] = min(self.humidities)
        
        # Wind speed statistics
        if self.wind_speeds:
            stats['avg_wind'] = statistics.mean(self.wind_speeds)
            stats['max_wind'] = max(self.wind_speeds)
        
        # Pressure statistics
        if self.pressures:
            stats['avg_pressure'] = statistics.mean(self.pressures)
        
        # Precipitation statistics
        if self.precipitations:
            stats['total_precip'] = sum(self.precipitations)
            stats['max_precip'] = max(self.precipitations)
            stats['precip_days'] = len([p for p in self.precipitations if p > 0])
        
        return stats

def main():
    current_key = None
    daily_stats = WeatherStats()
    max_temperatures = defaultdict(float)
    
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
            
        parts = line.split('\t')
        if len(parts) != 2:
            continue
            
        key, value = parts
        
        # Handle maximum temperature tracking
        if key.startswith('MAX_TEMP_'):
            year = key.replace('MAX_TEMP_', '')
            temp = float(value)
            if temp > max_temperatures[year]:
                max_temperatures[year] = temp
            continue
        
        # Handle daily statistics
        if current_key != key:
            if current_key is not None:
                # Output statistics for previous key
                stats = daily_stats.get_stats()
                if stats:
                    print(f"{current_key}\t{stats}")
            
            current_key = key
            daily_stats = WeatherStats()
        
        # Parse the values
        values = value.split(',')
        if len(values) == 5:
            daily_stats.add_observation(*values)
    
    # Output last key's statistics
    if current_key is not None:
        stats = daily_stats.get_stats()
        if stats:
            print(f"{current_key}\t{stats}")
    
    # Output highest temperatures by year
    for year, max_temp in max_temperatures.items():
        print(f"YEARLY_MAX_TEMP_{year}\t{max_temp}")

if __name__ == "__main__":
    main()