import json
import os
import subprocess
import tempfile
from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.http import JsonResponse, HttpResponse
from django.views import generic
from django.urls import reverse_lazy
from rest_framework.decorators import api_view
from rest_framework.response import Response
from . import models
from urllib.parse import urlparse

# import ollama

@api_view(['POST'])
def word2pdf(request):
    try:
        file_url = request.data.get('file_url')
        if not file_url:
            return Response({'error': 'File URL is required'}, status=400)

        # Extract the file path from the full URL
        parsed_url = urlparse(file_url)
        file_path = parsed_url.path.replace('/media/', '')
        full_path = os.path.join(settings.MEDIA_ROOT, file_path)

        print('-> DEBUG: file_url:', file_url)
        print('-> DEBUG: file_path:', file_path)
        print('-> DEBUG: full_path:', full_path)

        if not os.path.exists(full_path):
            return Response({'error': f'File not found at {full_path}'}, status=404)

        # Create temporary directory for conversion
        with tempfile.TemporaryDirectory() as temp_dir:
            # Run LibreOffice conversion
            cmd = [
                'libreoffice',
                '--headless',
                '--convert-to', 'pdf',
                '--outdir', temp_dir,
                full_path
            ]

            process = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )

            if process.returncode != 0:
                return Response({
                    'error': 'Conversion failed',
                    'details': process.stderr
                }, status=500)

            # Get the converted PDF file
            converted_pdf = os.path.join(temp_dir, os.path.splitext(os.path.basename(full_path))[0] + '.pdf')

            if not os.path.exists(converted_pdf):
                return Response({'error': 'Converted file not found'}, status=500)

            # Read the PDF file
            with open(converted_pdf, 'rb') as pdf_file:
                pdf_content = pdf_file.read()

            # Return PDF as blob response
            response = HttpResponse(pdf_content, content_type='application/pdf')
            response['Content-Disposition'] = 'inline; filename="converted.pdf"'
            return response

    except Exception as e:
        return Response({
            'error': 'Conversion failed',
            'details': str(e)
        }, status=500)

# def ask_service(request):
#     body =  json.loads(request.body)
#     query = body.get('message', '')

#     if not query:
#         return JsonResponse({'error': 'No query provided'})

#     print('-> Asking Query:', query)

#     with open('data/company.json', 'r') as file:
#         company_knowledge = file.read()

#     message = [
#         {
#             'role': 'system',
#             'content': 'Anda adalah asisten yang terampil dalam menjawab pertanyaan. Berikan respons dalam format yang jelas dan terstruktur. Jika pertanyaan berkaitan dengan Perusahaan, berikan jawaban dengan merujuk pada data pengetahuan Perusahaan.'
#         },
#         {
#             "role": "system",
#             "content": "Gunakan pengetahuan dari Pengetahuan Perusahaan yang tersedia. Jika pengetahuan tidak relevan, jawablah berdasarkan pemahaman umum."
#         },
#         {
#             "role": "assistant",
#             "content": f'Pengetahuan Perusahaan: \n\n {company_knowledge}'
#         },
#         {
#             'role': 'assistant',
#             'content': 'Jika pertanyaan tidak berkaitan dengan Perusahaan atau pengetahuan Perusahaan, berikan jawaban dengan merujuk pada pengetahuan umum.'
#         },
#         {
#             'role': 'user',
#             'content': query
#         },
#     ]

#     response = ollama.chat(
#         model='llama3.1:latest',
#         messages=message,
#         stream=False,
#     )
#     return JsonResponse({'reply': response.message.content})
