from django.contrib.auth.decorators import login_required
from django.contrib.sites.shortcuts import get_current_site
from django.shortcuts import render
from django.views.generic import ListView
from django.views.generic.base import TemplateView
from django.http import JsonResponse
from django.db.models import Count, Q
from django.utils.safestring import SafeString


from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework import renderers, exceptions
from rest_framework.schemas.coreapi import SchemaGenerator as CoreAPiChema


from apps.core.middleware import CoreRequestMiddleware

from apps.core.models import TraceLog

from apps.core.base.report import ScoresReport

import json
import logging

logger = logging.getLogger(__name__)


def download_scores_report(request):

    ext = request.GET.get('ext', 'pdf')
    report = ScoresReport(ext)

    r = report.async_report()

    return report.render_to_response()

# Create your views here.

# @login_required
# def index(request):
#     user = request.user
#     logger.info('****************************************************************')
#     logger.info(user)
#     context = {'user': user}
#     # return render(request, 'user_list.html', context)
#     return render(request, 'gitlab/index.html', context)




def tracelog_data(request):

    devices = TraceLog.objects.values('device').annotate(count=Count('id'))
    device_counts = {d['device']: d['count'] for d in devices}

    browsers = TraceLog.objects.values('browser').annotate(count=Count('id'))
    browser_counts = {d['browser']: d['count'] for d in browsers}

    _os = TraceLog.objects.values('os').annotate(count=Count('id'))
    os_counts = {d['os']: d['count'] for d in _os}

    data_logs = {
        'device_counts': device_counts,
        'browser_counts': browser_counts,
        'os_counts': os_counts
    }


    return JsonResponse(data_logs)




class TraceLogTemplateView(TemplateView):
    template_name = 'core/tracelogs.html'

    def get_trace_data_for_chart(self, d):
        keys = []
        values = []

        for item in dict(d).items():

            key =  item[0]
            value =  item[1] 
            keys.append(key)
            values.append(value)

        return keys, values 


    def get_trace_data_for_d3chart(self, d):
        
        result = []

        for item in dict(d).items():

            key =  item[0]
            value =  item[1]
            item = {'label': key, 'value': value} 
            result.append(item)
            

        return result 


    def get_context_data(self, *args, **kwargs):
        # Call the base implementation first to get a context
        context = super().get_context_data(**kwargs)

        # devices
        devices = TraceLog.objects.values('device').annotate(count=Count('id'))
        device_counts = {d['device']: d['count'] for d in devices}
        
        # browsers
        browsers = TraceLog.objects.values('browser').annotate(count=Count('id'))
        browser_counts = {d['browser']: d['count'] for d in browsers}

        # os
        _os = TraceLog.objects.values('os').annotate(count=Count('id'))
        os_counts = {d['os']: d['count'] for d in _os}

        # user login
        users = TraceLog.objects.filter((Q(http_referer__contains='/login') | Q(http_referer__contains='/api/token/')) & Q(action='view')).values(
             'user__pk',
             'user__email',
             'user__username',
             'user__first_name',
             'user__last_name',
             'user__is_staff'
            ).annotate(count=Count('id'))

        users_access = [
            {
                'id':d['user__pk'],
                'email':d['user__email'],
                'cant': d['count'],
                'username': d['user__username'],
                'first_name': d['user__first_name'],
                'last_name': d['user__last_name'],
                'is_staff': d['user__is_staff'],
                'full_name': f"{d['user__first_name']} {d['user__last_name']}"

            } for d in users]

        logger.info(users_access)


        tracelog_data = {
            "device_counts": device_counts,
            "browser_counts": browser_counts,
            "os_counts": os_counts,
            "users_access": users_access
        }

        browser_labels, browser_values = self.get_trace_data_for_chart(browser_counts)
        os_labels, os_values = self.get_trace_data_for_chart(os_counts)
        device_labels, device_values = self.get_trace_data_for_chart(device_counts)
       

        # Add in a QuerySet of all the books
        context['tracelog_data'] = SafeString(json.dumps(tracelog_data))
        context['browser_labels'] = SafeString(json.dumps(browser_labels))
        context['browser_values'] = SafeString(json.dumps(browser_values))
        context['os_labels'] = SafeString(json.dumps(os_labels))
        context['os_values'] = SafeString(json.dumps(os_values))
        context['device_labels'] = SafeString(json.dumps(device_labels))
        context['device_values'] = SafeString(json.dumps(device_values))
        context['users_access'] = SafeString(json.dumps(users_access))

        logger.info('****context***')
        logger.info(context)
        logger.info('*******')


        return context


