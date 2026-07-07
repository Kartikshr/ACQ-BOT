# chatbot/management/commands/import_faqs.py
import json
from django.core.management.base import BaseCommand
from faq.models import FAQ  

class Command(BaseCommand):
    help = 'Imports a list of FAQs from a JSON file into the database'

    def add_arguments(self, parser):
        # This allows you to pass the filename in the terminal
        parser.add_argument('json_file', type=str, help='The path to the JSON file to import')

    def handle(self, *args, **kwargs):
        json_file_path = kwargs['json_file']

        try:
            with open(json_file_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
                
                created_count = 0
                updated_count = 0

                for item in data:
                    # update_or_create finds the item by 'faq_id'. 
                    # If it exists, it updates it. If not, it creates it.
                    faq, created = FAQ.objects.update_or_create(
                        faq_id=item['id'],
                        defaults={
                            'question': item['question'],
                            'answer': item['answer']
                        }
                    )
                    
                    if created:
                        created_count += 1
                    else:
                        updated_count += 1

            self.stdout.write(self.style.SUCCESS(
                f'Successfully processed file! Created: {created_count}, Updated: {updated_count}'
            ))

        except FileNotFoundError:
            self.stdout.write(self.style.ERROR(f'Error: Could not find the file "{json_file_path}".'))
        except json.JSONDecodeError:
            self.stdout.write(self.style.ERROR('Error: The file is not valid JSON.'))
        except KeyError as e:
             self.stdout.write(self.style.ERROR(f'Error: Missing expected key in JSON data: {e}'))