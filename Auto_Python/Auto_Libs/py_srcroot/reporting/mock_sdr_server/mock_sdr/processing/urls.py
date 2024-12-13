from django.conf.urls.defaults import patterns, include, url
from django.views.generic.simple import redirect_to

urlpatterns = patterns('',
    url(r'^$', redirect_to, {'url': '/admin/processing/'}),
    url(r'^new$', 'processing.views.new_directive', name='new_directive'),
)
