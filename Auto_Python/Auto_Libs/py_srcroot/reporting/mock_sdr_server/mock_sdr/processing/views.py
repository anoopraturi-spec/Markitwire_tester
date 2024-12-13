from django.http import HttpResponse, Http404
from django.template import RequestContext, loader

from models import *


def new_directive(request):
    if request.method != "POST":
        raise Http404
    data = dict(request.POST.items())
    directive = Directive(**data)
    directive.save()
    return HttpResponse("%s created" % directive)
