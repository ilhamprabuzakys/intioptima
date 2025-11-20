import django_filters as filters

from . import models

class cutiFilter(filters.FilterSet):
    class Meta:
        model = models.cuti
        fields = {
            'created_at': ['exact', 'lt', 'lte', 'gt', 'gte'],
            'updated_at': ['exact', 'lt', 'lte', 'gt', 'gte'],
            'date_start': ['exact', 'lt', 'lte', 'gt', 'gte'],
            'date_end': ['exact', 'lt', 'lte', 'gt', 'gte'],
            'status': ['exact', 'in'],
            'jenis': ['exact', 'in'],
            'created_by': ['exact'],
        }
