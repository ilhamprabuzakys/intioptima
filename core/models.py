from random import choice
from django.db import models
from django.urls import reverse
from django.contrib.auth.models import User

class role(models.Model):
    name = models.CharField(max_length=10, unique=True)
    title = models.CharField(max_length=10, unique=True, null=True, blank=True)
    description = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.name.capitalize()
    
class client(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    name = models.CharField(max_length=100)
    icon = models.ImageField(upload_to='upload/clients/', null=True, blank=True)

class client_task(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    nama = models.CharField(max_length=100)
    client = models.ForeignKey(client, on_delete=models.SET_NULL, null=True)
    tahun = models.IntegerField(default=0)
    file = models.FileField(upload_to='upload/client/task/', null=True, blank=True)

    class Meta:
        ordering = ['-tahun']

class profile(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    joined_at = models.DateTimeField(null=True, blank=True)

    phone = models.CharField(max_length=20, blank=True, null=True)
    nik = models.CharField(max_length=20, blank=True, null=True)
    visible_password = models.CharField(max_length=100, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    avatar = models.ImageField(upload_to='upload/photos/', blank=True, null=True)
    role = models.ForeignKey(role, on_delete=models.SET_NULL, null=True)
    user = models.OneToOneField('auth.User', on_delete=models.CASCADE)
    total_cuti = models.PositiveIntegerField(default=12)
    skills = models.JSONField(default=dict, blank=True, null=True)

    @property
    def jabatan(self):
        return self.role.title if self.role else "-"

    def __str__(self):
        return f'Karyawan {self.user.username}'

    class Meta:
        ordering = ['user__first_name']

class cuti(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, editable=False)
    updated_at = models.DateTimeField(auto_now=True, editable=False)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True, related_name="cuti")
    
    jenis = models.CharField(max_length=10, default="sakit", choices=[("sakit", "Sakit"), ("cuti", "Cuti")])
    date_start = models.DateField()
    date_end = models.DateField()
    keterangan = models.TextField()
    file = models.FileField(upload_to="upload/files/cuti/", null=True, blank=True)
    status = models.CharField(max_length=10, default="pending", choices=[("pending", "Pending"), ("approved", "Approved"), ("rejected", "Rejected")])
    
    @property
    def total_hari(self):
        return (self.date_end - self.date_start).days

    class Meta:
        pass

class lembur(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, editable=False)
    updated_at = models.DateTimeField(auto_now=True, editable=False)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True, related_name="lembur")

    date_start = models.DateField()
    date_end = models.DateField()
    is_work_day = models.BooleanField(default=False)
    proyek = models.CharField(max_length=100)
    client = models.ForeignKey(client, on_delete=models.SET_NULL, null=True)
    daftar_karyawan = models.ManyToManyField(profile, related_name="lembur")
    
    @property
    def total_hari(self):
        return (self.date_end - self.date_start).days

    class Meta:
        pass

class pengumuman(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, editable=False)
    updated_at = models.DateTimeField(auto_now=True, editable=False)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True, related_name="pengumuman")

    judul = models.CharField(max_length=100)
    konten = models.TextField()

    date_start = models.DateField()
    date_end = models.DateField()
    
    @property
    def total_hari(self):
        return (self.date_end - self.date_start).days

    class Meta:
        pass

class portal(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, editable=False)
    updated_at = models.DateTimeField(auto_now=True, editable=False)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True, related_name="portal")
    
    judul = models.CharField(max_length=100)
    tipe = models.CharField(max_length=10, default="text", choices=[("text", "Text"), ("picture", "Picture")])
    konten = models.TextField(blank=True, null=True)
    gambar = models.ImageField(upload_to="upload/portal/", blank=True, null=True)
    date = models.DateField(blank=True, null=True)
    accompany = models.CharField(max_length=100, blank=True, null=True)
    location = models.CharField(max_length=255, blank=True, null=True)
    

    class Meta:
        pass

class katalog(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, editable=False)
    updated_at = models.DateTimeField(auto_now=True, editable=False)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True, related_name="katalog")

    judul = models.CharField(max_length=100)
    konten = models.TextField()
    gambar = models.ImageField(upload_to="upload/portal/", blank=True, null=True)
    link = models.TextField()

    class Meta:
        pass

class dokumen(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, editable=False)
    updated_at = models.DateTimeField(auto_now=True, editable=False)
    belongsto = models.ForeignKey(profile, on_delete=models.CASCADE, blank=True, null=True, related_name="dokumen")
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True, related_name="dokumen")
    
    JENIS_DOKUMEN_CHOICES = [
        ('kontrak', 'Kontrak Kerja'),
        ('slip_gaji', 'Slip Gaji'),
        ('surat', 'Surat'),
        ('absensi', 'Absensi'),
        ('sertifikat', 'Sertifikat'),
        ('ijazah', 'Ijazah'),
        ('ttd', 'Tanda Tangan'),
        ('lainnya', 'Lainnya'),

    ]
    jenis_dokumen = models.CharField(
        max_length=20,
        choices=JENIS_DOKUMEN_CHOICES,
        default='kontrak'
    )
    file = models.FileField(upload_to="upload/files/")
    nama_dokumen = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        pass