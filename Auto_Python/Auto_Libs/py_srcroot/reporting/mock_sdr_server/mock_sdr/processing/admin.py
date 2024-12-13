from processing.models import *
from django.contrib import admin


class ReportAdmin(admin.ModelAdmin):
    list_display = ['id', 'active', 'type', 'trade_id', 'action', 'directive',
                    'queue', 'create_time', 'update_time']
    list_filter = ['queue', 'active', 'type', 'action', 'create_time']


class DirectiveAdmin(admin.ModelAdmin):
    list_display = ['id', 'active', 'trade_id', 'action',
                    'create_time', 'update_time']
    list_filter = ['active', 'action', 'create_time']


class InQueueAdmin(admin.ModelAdmin):
    list_display = ['id', 'active', 'name', 'out_queue']


class OutQueueAdmin(admin.ModelAdmin):
    list_display = ['id', 'active', 'name', 'in_queue']


admin.site.register(Report, ReportAdmin)
admin.site.register(Directive, DirectiveAdmin)
admin.site.register(InQueue, InQueueAdmin)
admin.site.register(OutQueue, OutQueueAdmin)

