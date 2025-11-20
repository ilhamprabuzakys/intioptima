from django.contrib.auth.models import User
from rest_framework import serializers

from . import models

class userSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()

    class Meta:
        model = User
        exclude = ['password', 'groups', 'user_permissions']
        
    def validate_username(self, value):
        user = self.instance
        if user and user.username == value:
            return value
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("Username sudah digunakan.")
        return value

    def get_name(self, obj):
        return f"{obj.first_name} {obj.last_name}"
    
class profileSerializer(serializers.ModelSerializer):
    vuser = serializers.SerializerMethodField()
    role_name = serializers.ReadOnlyField(source='jabatan')
    
    class Meta:
        model = models.profile
        exclude = []
        
    def get_vuser(self, obj):
        return userSerializer(obj.user).data

class dokumenSerializer(serializers.ModelSerializer):
    created_by = serializers.ReadOnlyField(source='created_by.username')
    belongsto = serializers.ReadOnlyField(source='belongsto.user.username')
    
    class Meta:
        model = models.dokumen
        exclude = []
        datatables_always_serialize = ('file')

class cutiSerializer(serializers.ModelSerializer):
    created_by = serializers.SerializerMethodField()
    total_hari = serializers.SerializerMethodField()

    class Meta:
        model = models.cuti
        exclude = []
        datatables_always_serialize = ('id', 'jenis', 'file', 'keterangan', 'created_at')
        
    def get_total_hari(self, obj):
        return obj.total_hari

    def get_created_by(self, obj):
        return userSerializer(obj.created_by).data

class lemburSerializer(serializers.ModelSerializer):
    created_by = serializers.SerializerMethodField()
    total_hari = serializers.SerializerMethodField()

    class Meta:
        model = models.lembur
        exclude = []
        datatables_always_serialize = ('id', 'jenis', 'file', 'keterangan', 'created_at')
        
    def get_total_hari(self, obj):
        return obj.total_hari

    def get_created_by(self, obj):
        return userSerializer(obj.created_by).data

class pengumumanSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.pengumuman
        exclude = []

class portalSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.portal
        exclude = []

class katalogSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.katalog
        exclude = []
        datatables_always_serialize = ('id', 'gambar', 'judul', 'konten', 'link')
        

class roleSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.role
        exclude = []
        datatables_always_serialize = ('id', 'name', 'description')

class clientSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.client
        exclude = []
        datatables_always_serialize = ('id', 'name', 'icon')