# dataset csv used: https://catalog.data.gov/dataset/mta-metro-north-delay-verification-beginning-2012

import csv
import os
from collections import Counter
from datetime import datetime

delay_minutes_list = []
csv_data = []

option_list = {
    1: "Check the average delay for a station",
    2: "Exit",
}


def clear_terminal():
   os.system('cls' if os.name == 'nt' else 'clear')

def delay_manager(csv_data):
   global delay_minutes_list
   while True:
       while True:
           station_name = input("Enter the station name in which you want to check the delay data on (if you want to exit, enter 'exit'): ")
           station_data = check_valid_station(csv_data, station_name)
           if station_data is None:
               continue
           else:
               break
       unique_dates = set()
       for row in station_data:
           if row['Service Date']:
               unique_dates.add(row['Service Date'].date())
       delay_dates = set()
       for row in station_data:
           if row['Service Date'] and row.get('Status') == 'Late':
               delay_dates.add(row['Service Date'].date())
               
       if not delay_dates:
           print(f"No delays found for station: {station_name}")
           return
       if len(delay_minutes_list) > 0:
           delay_minutes_list.clear()

       for row in station_data:
           if row.get('Status') == 'Late' and row.get('Minutes Late'):
               try:
                   minutes = float(row['Minutes Late'])
                   delay_minutes_list.append(minutes)
               except (ValueError, TypeError):
                   pass
       delay_frequency = len(unique_dates) / len(delay_dates) if delay_dates else 0
       delay_reasons = set()
       for row in station_data:
           if row.get('Status') == 'Late' and row.get('Delay Category'):
               delay_reasons.add(row['Delay Category'])
       daily_delays = {}
       for row in station_data:
           if row.get('Status') == 'Late' and row['Service Date'] and row.get('Minutes Late'):
               date = row['Service Date'].date()
               try:
                   minutes = float(row['Minutes Late'])
                   if date not in daily_delays:
                       daily_delays[date] = []
                   daily_delays[date].append(minutes)
               except (ValueError, TypeError):
                   pass
       daily_delay_sums = [sum(minutes) for minutes in daily_delays.values()]
       daily_delay_counts = [len(minutes) for minutes in daily_delays.values()]
       avg_delay_per_day = sum(daily_delay_sums) / len(daily_delay_sums) if daily_delay_sums else 0
       
       avg_delays_per_day = sum(daily_delay_counts) / len(daily_delay_counts) if daily_delay_counts else 0

       clear_terminal()

       print(f"{'=' * 75}")
       print(f" The average delay for {station_name} is {sum(delay_minutes_list) / len(delay_minutes_list) if delay_minutes_list else 0:.2f} minutes per delay occurrence.")
       print(f" On average, there are {avg_delays_per_day:.2f} delay occurrences per day with delays.")
       print(f"{'=' * 75}")
       print(f" Reasons for the delay include \n * {'\n * '.join(delay_reasons)}.")
       print(f"{'=' * 75}")

       while True:
           user_again = input("Would you like to check another station? (y/n): ")
           if user_again.lower() == "n":
               return
           elif user_again.lower() == "y":
               print("Restarting...")
               clear_terminal()
               break
           else:
               print("Invalid input. Please enter 'y' or 'n'.")
               continue


def check_valid_station(csv_data, station_name):
   station_data = []
   station_name_lower = station_name.lower()
   
   for row in csv_data:
       if ((row.get('Location Name') and row['Location Name'].lower() == station_name_lower) or
           (row.get('Depart Station') and row['Depart Station'].lower() == station_name_lower) or
           (row.get('Arrive Station') and row['Arrive Station'].lower() == station_name_lower)):
           station_data.append(row)
   
   if not station_data:
       print(f"No data found for station: {station_name}. Please make sure you spelled the station name correctly.")
       return None
   else:
       return station_data


def main_loop(csv_data):
   while True:
       clear_terminal()
       print("=" * 70)
       print("Welcome to the MTA Delay Data Analyzer")
       print("=" * 70)
       print("Please select an option from the following list:")

       for key, value in option_list.items():
           print(f"* {key}: {value}")
       print("=" * 70)
       user_choice = input("Enter your choice: ")
       if user_choice == "1":
           delay_manager(csv_data)
           continue
          
       elif user_choice == "2":
           return
       elif user_choice.lower() == "exit":
           return
       else:
           print("Invalid input. Please enter a valid option.")
           continue


print("Loading train data...")
   
csv_data = []
with open("MTA_Data_North.csv", 'r') as file:
    csv_reader = csv.DictReader(file)
    for row in csv_reader:
        csv_data.append(row)

print("Train data loaded successfully.")
print("Processing train data...")


for row in csv_data:
    if row['Service Date']:
        try:
            row['Service Date'] = datetime.strptime(row['Service Date'], '%m/%d/%Y')
        except ValueError:
            row['Service Date'] = None
stations = set()
for row in csv_data:
    if row.get('Location Name') and row['Location Name'] != '':
        stations.add(row['Location Name'])
    if row.get('Depart Station') and row['Depart Station'] != '':
        stations.add(row['Depart Station'])
    if row.get('Arrive Station') and row['Arrive Station'] != '':
        stations.add(row['Arrive Station'])

unique_stations = sorted(list(stations))
station_to_index = {station: i for i, station in enumerate(unique_stations)}

print(f"Found {len(unique_stations)} unique stations along the MTA North that have delay data.")

main_loop(csv_data)
