import os
import string
import subprocess
import tempfile
from django.contrib.auth.models import User
from django.http import HttpResponse
import django_filters
from jinja2 import Environment
from rest_framework import viewsets, permissions
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework import status
from docxtpl import DocxTemplate
from django.conf import settings
from docx2pdf import convert
import io

from . import serializers
from . import models
from . import filters as c_filters

from django_filters.rest_framework import DjangoFilterBackend

class dokumenViewSet(viewsets.ModelViewSet):
    """ViewSet for the dokumen class"""

    queryset = models.dokumen.objects.all()
    serializer_class = serializers.dokumenSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        user = self.request.user
        belongsto = self.request.data.get('belongsto', user.karyawan)
        serializer.save(created_by=user, belongsto=belongsto)

class cutiViewSet(viewsets.ModelViewSet):
    """ViewSet for the cuti class"""

    queryset = models.cuti.objects.all()
    serializer_class = serializers.cutiSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_class = c_filters.cutiFilter

    """
        When adding a new cuti, the user's total cuti count wouldn't be updated at first because the default condition is still pending
    """
    def perform_create(self, serializer):
        user = self.request.user
        date_start = self.request.data.get('date_start')
        date_end = self.request.data.get('date_end')

        existing_cuti = models.cuti.objects.filter(
            created_by=user,
            date_start=date_start,
            date_end=date_end
        )

        if existing_cuti.exists():
            raise ValidationError({
                'errors': {
                    'date_start': f'Cuti pada tanggal {date_start} sudah ada'
                }
            })

        serializer.save(created_by=user)

    """
        When updating a cuti, the user's total cuti count would be updated depends on status value
    """
    def get_queryset(self):
        user = self.request.user
        user_role = user.profile.role.name
        
        if user_role != 'admin':
            return models.cuti.objects.filter(created_by=user)

    def perform_update(self, serializer):
        instance = serializer.instance
        user = instance.created_by
        old_status = instance.status
        new_status = serializer.validated_data.get('status')
        
        print('-> DEBUG: old_status', old_status)
        print('-> DEBUG: new_status', new_status)

        # If status is being changed to approved, reduce total_cuti
        if new_status == 'approved' and old_status != 'approved':
            print('-> DEBUG: old total_cuti', user.profile.total_cuti)
            user.profile.total_cuti -= 1
            user.profile.save()
            print('-> DEBUG: total_cuti', user.profile.total_cuti)
            
        # If status is being changed from approved to pending/rejected, add back total_cuti
        elif old_status == 'approved' and new_status in ['pending', 'rejected']:
            if user.profile.total_cuti != 12:
                print('-> DEBUG: old total_cuti', user.profile.total_cuti)
                user.profile.total_cuti += 1
                user.profile.save()
                print('-> DEBUG: new total_cuti', user.profile.total_cuti)

        serializer.save(created_by=user)

    """ Revert total cuti count when deleting a cuti """
    def perform_destroy(self, instance):
        user = self.request.user
        user.profile.total_cuti = user.profile.total_cuti + 1
        user.profile.save()
        instance.delete()

class pengumumanViewSet(viewsets.ModelViewSet):
    """ViewSet for the pengumuman class"""

    queryset = models.pengumuman.objects.all()
    serializer_class = serializers.pengumumanSerializer
    permission_classes = [permissions.AllowAny]

class profileViewSet(viewsets.ModelViewSet):
    """ViewSet for the profile class"""

    queryset = models.profile.objects.all()
    serializer_class = serializers.profileSerializer
    permission_classes = [permissions.AllowAny]
    
    @action(detail=True, methods=['post'])
    def change_password(self, request, pk=None):
        user = request.user
        current_password = request.data.get('current_password')
        new_password = request.data.get('new_password')

        if not current_password or not new_password:
            return Response({
                'error': 'Current password and new password are required'
            }, status=status.HTTP_400_BAD_REQUEST)

        # Verify current password
        if not user.check_password(current_password):
            return Response({
                'error': 'Current password is incorrect'
            }, status=status.HTTP_400_BAD_REQUEST)

        # Set new password
        user.set_password(new_password)
        user.save()

        return Response({
            'message': 'Password successfully updated'
        }, status=status.HTTP_200_OK)
    
    def perform_update(self, serializer):
        user = self.request.user
        avatar = self.request.data.get('avatar', None)
        avatar_remove = self.request.data.get('avatar_remove', False)
        
        def remove_file(path):
            if os.path.isfile(path):
                os.remove(path)

        if avatar:
            old_avatar_path = user.profile.avatar.path

            print('Is file:', os.path.isfile(old_avatar_path))

            remove_file(old_avatar_path)
            print('Old avatar deleted from path', old_avatar_path)
        else:
            print('No avatar uploaded')
            
            if avatar_remove:
                old_avatar_path = user.profile.avatar.path
                remove_file(old_avatar_path)
                print('Old avatar deleted from path', old_avatar_path)
                serializer.save(avatar='upload/foto/default.jpg')
                
        user.first_name = self.request.data.get('first_name', user.first_name)
        user.last_name = self.request.data.get('last_name', user.last_name)
        user.email = self.request.data.get('email', user.email)
        user.save()
        
        serializer.save()

    @action(detail=True, methods=['get'])
    def generate_pdf(self, request, pk=None):
        try:
            profile = self.get_object()
            user = profile.user

            def to_letter(value):
                try:
                    return string.ascii_lowercase[value - 1]
                except IndexError:
                    return '?'
                
            def trim(value):
                return value.strip()
            
            def normalize_space(value):
                return ' '.join(value.strip().split())

            env = Environment()
            env.filters['to_letter'] = to_letter
            env.filters['trim'] = trim
            env.filters['normalize_space'] = normalize_space
            env.filters['to_upper'] = str.upper
            
            # Prepare context
            context = {
                'name': f"{user.first_name} {user.last_name}",
                'phone': profile.phone,
                'email': user.email,
                'skills': profile.skills
            }
            
            docx_path = ''
            
            # Load template
            with tempfile.NamedTemporaryFile(suffix='.docx', delete=False) as tmp_docx:
                template_path = os.path.join(settings.MEDIA_ROOT, 'template', 'profile.docx')
                doc = DocxTemplate(template_path)
                doc.render(context, env)
                doc.save(tmp_docx.name)
                docx_path = tmp_docx.name
                
            with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp_pdf:
                subprocess.run([
                    'libreoffice',
                    '--headless',
                    '--convert-to', 'pdf',
                    '--outdir', os.path.dirname(tmp_pdf.name),
                    docx_path
                ], check=True)

                pdf_path = docx_path.replace('.docx', '.pdf')

                with open(pdf_path, 'rb') as f:
                    file_data = f.read()

                os.remove(docx_path)
                os.remove(pdf_path)
                
                filename = f"{user.first_name} {user.last_name}"

                response = HttpResponse(file_data, content_type='application/pdf')
                response['Content-Disposition'] = f'attachment; filename="{filename}.pdf"'
                return response
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=['get'])
    def list_pengajuan(self, request, pk=None):
        profile = self.get_object()
        user = profile.user

        # Get all cuti records for the user
        cuti_records = models.cuti.objects.filter(created_by=user)
        
        # Group cuti by jenis
        cuti_by_jenis = {}
        for cuti in cuti_records:
            jenis = cuti.jenis
            if jenis not in cuti_by_jenis:
                cuti_by_jenis[jenis] = []
            cuti_by_jenis[jenis].append(serializers.cutiSerializer(cuti).data)

        # Get all lembur records for the user
        lembur_records = models.lembur.objects.filter(created_by=user)
        lembur_data = serializers.lemburSerializer(lembur_records, many=True).data

        # Construct the response
        response_data = {
            "results": {
                "cuti": cuti_by_jenis,
                "lembur": lembur_data
            }
        }

        return Response(response_data)

class portalViewSet(viewsets.ModelViewSet):
    """ViewSet for the portal class"""

    queryset = models.portal.objects.all()
    serializer_class = serializers.portalSerializer
    permission_classes = [permissions.AllowAny]

class roleViewSet(viewsets.ModelViewSet):
    """ViewSet for the role class"""

    queryset = models.role.objects.all()
    serializer_class = serializers.roleSerializer
    permission_classes = [permissions.IsAuthenticated]

class userViewSet(viewsets.ModelViewSet):
    """ViewSet for the User class"""

    queryset = User.objects.all()
    serializer_class = serializers.userSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        try:
            user = serializer.save()
            
            role_id = self.request.data.get('role')
            
            raw_password = self.request.data.get('password')

            if raw_password:
                user.set_password(raw_password)
                user.save()
                
            print('Role ID:', role_id)
            
            profile_obj = models.profile.objects.create(
                user=user,
                role_id=role_id,
                visible_password=raw_password,
                avatar='upload/foto/default.jpg'
            )
        except Exception as e:
            print(f"An error occurred: {e}")

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        role_id = request.data.get('role')

        try:
            profile_obj = instance.profile
            if role_id:
                profile_obj.role.id = role_id
            profile_obj.save()
        except models.profile.DoesNotExist:
            profile_obj = models.profile.objects.create(
                user=instance,
                role_id=role_id,
                notelp=notelp,
                avatar='upload/foto/default.jpg'
            )
        return Response(serializer.data)

class katalogViewSet(viewsets.ModelViewSet):
    """ViewSet for the katalog class"""

    queryset = models.katalog.objects.all()
    serializer_class = serializers.katalogSerializer
    permission_classes = [permissions.IsAuthenticated]


class clientViewSet(viewsets.ModelViewSet):
    """ViewSet for the client class"""

    queryset = models.client.objects.all()
    serializer_class = serializers.clientSerializer
    permission_classes = [permissions.IsAuthenticated]