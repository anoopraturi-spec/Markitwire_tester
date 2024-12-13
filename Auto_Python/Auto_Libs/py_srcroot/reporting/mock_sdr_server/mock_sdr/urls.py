import os
from django.conf.urls.defaults import patterns, include, url
from django.views.generic.simple import redirect_to
from django.conf.urls.static import static

from django.conf import settings

from django.contrib import admin
admin.autodiscover()

def get_static():
    # static() is not meant to be used in production, so it's normally
    # disabled when setting.DEBUG = False
    debug, settings.DEBUG = settings.DEBUG, True
    urls = static(settings.ADMIN_MEDIA_PREFIX,
                    document_root=os.path.join(settings.STATIC_ROOT, 'admin'))
    settings.DEBUG = debug
    return urls


urlpatterns = patterns('',
    url(r'^/?$', redirect_to, {'url': '/admin/processing/'}),
    url(r'^reports/', include('processing.urls')),
    url(r'^admin/', include(admin.site.urls)),
    ) + get_static()
