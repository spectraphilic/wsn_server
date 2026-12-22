import datetime

from django.contrib import admin
from rangefilter.filters import DateTimeRangeFilter

from . import models, models_unmanaged


def get_fields(model, replace=None):
    if replace is None:
        replace = {}

    return [replace.get(field.name, field.name) for field in model._meta.get_fields()]


class ReadOnlyModelAdmin(admin.ModelAdmin):

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


def make_readonly_admin_with_formatted_timestamp(model_class, timestamp_field='timestamp'):
    class DynamicTimestampAdmin(ReadOnlyModelAdmin):
        def __init__(self, model, admin_site):
            replace = {timestamp_field: 'formatted_timestamp'}
            self.list_display = get_fields(model, replace=replace)
            super().__init__(model, admin_site)

        @admin.display(description=timestamp_field.capitalize(), ordering=timestamp_field)
        def formatted_timestamp(self, obj):
            ts_value = getattr(obj, timestamp_field)
            if ts_value is None:
                return None
            if not isinstance(ts_value, datetime.datetime):
                # Numeric epoch column (UInt32/UInt64): seconds, or
                # milliseconds above 1e10
                if ts_value > 1e10:
                    ts_value /= 1000
                ts_value = datetime.datetime.fromtimestamp(ts_value, tz=datetime.UTC)
            return ts_value.strftime('%Y-%m-%d %H:%M:%S')

    DynamicTimestampAdmin.__name__ = f'{model_class.__name__}Admin'
    return DynamicTimestampAdmin


models_to_register = [
    models_unmanaged.FinseSommer,
    models_unmanaged.FinsefluxBiomet,
    models_unmanaged.FinsefluxStationstatus,
    models_unmanaged.GruvebadetData,
    models_unmanaged.GruvebadetDiagnostic,
    models_unmanaged.Mammamia3Mm3Borehole,
    models_unmanaged.Mammamia3Mm3Surface,
    models_unmanaged.Mobileflux2Biomet,
    models_unmanaged.MobilefluxBiomet,
    models_unmanaged.MobilefluxStationstatus,
]

for model in models_to_register:
    admin.site.register(model, make_readonly_admin_with_formatted_timestamp(model))


#
# HFdata
#
class BaseHfdataAdmin(ReadOnlyModelAdmin):
    """
    Base admin class for High-Frequency Data models.
    Handles common list filters and timestamp formatting.
    """
    list_filter = [
        ('timestamp', DateTimeRangeFilter),
    ]

    def get_list_display(self, request):
        # Dynamically get fields for the current model (self.model)
        # replacing 'timestamp' with the formatted version.
        return get_fields(self.model, replace={'timestamp': 'formatted_timestamp'})

    @admin.display(description='Timestamp', ordering='timestamp')
    def formatted_timestamp(self, obj):
        # Format the timestamp with milliseconds
        return obj.timestamp.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]


@admin.register(models_unmanaged.FinsefeteneHfdata)
class FinsefeteneHfdataAdmin(BaseHfdataAdmin):
    pass

@admin.register(models_unmanaged.FinsefluxHfdata)
class FinsefluxHfdataAdmin(BaseHfdataAdmin):
    pass

@admin.register(models_unmanaged.MobilefluxHfdata)
class MobilefluxHfdataAdmin(BaseHfdataAdmin):
    pass

@admin.register(models_unmanaged.Myr1HfdataMerged)
class Myr1HfdataMergedAdmin(BaseHfdataAdmin):
    pass

@admin.register(models_unmanaged.Myr2Hfdata)
class Myr2HfdataAdmin(BaseHfdataAdmin):
    pass


#
# Postproc
#

@admin.register(models.AdventdalenPostproc)
class AdventdalenPostproc(ReadOnlyModelAdmin):
    list_display = get_fields(models.AdventdalenPostproc)

@admin.register(models.FinsefetenePostproc)
class FinsefetenePostproc(ReadOnlyModelAdmin):
    list_display = get_fields(models.FinsefetenePostproc)

@admin.register(models.FinsefluxPostproc)
class FinsefluxPostproc(ReadOnlyModelAdmin):
    list_display = get_fields(models.FinsefluxPostproc)

@admin.register(models.MobilefluxPostproc)
class MobilefluxPostproc(ReadOnlyModelAdmin):
    list_display = get_fields(models.MobilefluxPostproc)

@admin.register(models.Myr1Postproc)
class Myr1Postproc(ReadOnlyModelAdmin):
    list_display = get_fields(models.Myr1Postproc)

@admin.register(models.Myr2Postproc)
class Myr2Postproc(ReadOnlyModelAdmin):
    list_display = get_fields(models.Myr2Postproc)

@admin.register(models.Myr3Postproc)
class Myr3Postproc(ReadOnlyModelAdmin):
    list_display = get_fields(models.Myr3Postproc)
