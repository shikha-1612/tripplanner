# management/commands/load_destinations.py
# Place this file at: travel/management/commands/load_destinations.py

import json
from django.core.management.base import BaseCommand
from django.db import transaction
from travel.models import Country, State, City


class Command(BaseCommand):
    help = 'Load countries, states, and cities from a JSON data source'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before loading',
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Clearing existing data...')
            City.objects.all().delete()
            State.objects.all().delete()
            Country.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('Data cleared'))

        self.stdout.write('Loading destination data...')
        
        # Sample data structure - replace with real API call or JSON file
        destinations_data = self.get_sample_data()
        
        countries_created = 0
        states_created = 0
        cities_created = 0

        for country_code, country_data in destinations_data.items():
            country, _ = Country.objects.get_or_create(
                code=country_code,
                defaults={
                    'name': country_data['name'],
                    'flag_emoji': country_data.get('flag_emoji', '🌍')
                }
            )
            countries_created += 1
            
            for state_code, state_data in country_data.get('states', {}).items():
                state, _ = State.objects.get_or_create(
                    country=country,
                    code=state_code,
                    defaults={'name': state_data['name']}
                )
                states_created += 1
                
                for city_name in state_data.get('cities', []):
                    city, _ = City.objects.get_or_create(
                        state=state,
                        name=city_name,
                        defaults={
                            'country': country,
                            'is_major_city': True
                        }
                    )
                    cities_created += 1

        self.stdout.write(self.style.SUCCESS(
            f'Successfully loaded:\n'
            f'  - {countries_created} countries\n'
            f'  - {states_created} states/provinces\n'
            f'  - {cities_created} cities'
        ))

    @staticmethod
    def get_sample_data():
        """
        Sample data structure. In production, use:
        - A real API: https://restcountries.com/ + https://api.weatherapi.com/
        - A GeoJSON dataset
        - A pre-built CSV/JSON file with worldwide data
        
        Example: https://github.com/dr5hn/countries-states-cities-database
        """
        return {
            'US': {
                'name': 'United States',
                'flag_emoji': '🇺🇸',
                'states': {
                    'CA': {
                        'name': 'California',
                        'cities': ['Los Angeles', 'San Francisco', 'San Diego', 'Sacramento', 'San Jose']
                    },
                    'NY': {
                        'name': 'New York',
                        'cities': ['New York City', 'Buffalo', 'Rochester', 'Yonkers', 'Syracuse']
                    },
                    'TX': {
                        'name': 'Texas',
                        'cities': ['Houston', 'Dallas', 'Austin', 'San Antonio', 'Fort Worth']
                    },
                    'FL': {
                        'name': 'Florida',
                        'cities': ['Miami', 'Orlando', 'Tampa', 'Jacksonville', 'Fort Lauderdale']
                    },
                }
            },
            'IN': {
                'name': 'India',
                'flag_emoji': '🇮🇳',
                'states': {
                    'UP': {
                        'name': 'Uttar Pradesh',
                        'cities': ['Lucknow', 'Kanpur', 'Varanasi', 'Agra', 'Meerut']
                    },
                    'MH': {
                        'name': 'Maharashtra',
                        'cities': ['Mumbai', 'Pune', 'Nagpur', 'Aurangabad', 'Nashik']
                    },
                    'DL': {
                        'name': 'Delhi',
                        'cities': ['New Delhi', 'Delhi']
                    },
                    'RJ': {
                        'name': 'Rajasthan',
                        'cities': ['Jaipur', 'Jodhpur', 'Udaipur', 'Ajmer', 'Bikaner']
                    },
                }
            },
            'FR': {
                'name': 'France',
                'flag_emoji': '🇫🇷',
                'states': {
                    'IDF': {
                        'name': 'Île-de-France',
                        'cities': ['Paris', 'Versailles', 'Boulogne-Billancourt']
                    },
                    'PACA': {
                        'name': 'Provence-Alpes-Côte d\'Azur',
                        'cities': ['Nice', 'Marseille', 'Cannes', 'Monaco']
                    },
                    'BFC': {
                        'name': 'Bourgogne-Franche-Comté',
                        'cities': ['Dijon', 'Besançon', 'Lyon']
                    },
                }
            },
            'JP': {
                'name': 'Japan',
                'flag_emoji': '🇯🇵',
                'states': {
                    'TK': {
                        'name': 'Tokyo',
                        'cities': ['Tokyo', 'Shinjuku', 'Shibuya']
                    },
                    'OS': {
                        'name': 'Osaka',
                        'cities': ['Osaka', 'Kyoto', 'Kobe']
                    },
                    'KN': {
                        'name': 'Kanagawa',
                        'cities': ['Yokohama', 'Kawasaki']
                    },
                }
            },
            'TH': {
                'name': 'Thailand',
                'flag_emoji': '🇹🇭',
                'states': {
                    'BK': {
                        'name': 'Bangkok',
                        'cities': ['Bangkok', 'Nonthaburi']
                    },
                    'CN': {
                        'name': 'Chiang Mai',
                        'cities': ['Chiang Mai', 'Chiang Rai']
                    },
                    'PN': {
                        'name': 'Phuket',
                        'cities': ['Phuket', 'Patong', 'Pattaya']
                    },
                }
            },
            'ID': {
                'name': 'Indonesia',
                'flag_emoji': '🇮🇩',
                'states': {
                    'BA': {
                        'name': 'Bali',
                        'cities': ['Denpasar', 'Ubud', 'Seminyak', 'Sanur']
                    },
                    'JI': {
                        'name': 'Jakarta',
                        'cities': ['Jakarta', 'Bogor']
                    },
                }
            },
        }
