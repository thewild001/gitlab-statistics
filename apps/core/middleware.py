#from django.contrib.auth.middleware import AuthenticationMiddleware
from django.core.cache import cache
from django.utils.functional import SimpleLazyObject
from django.conf import settings
from django.contrib import auth

from django_user_agents.utils import get_user_agent
from apps.core.models.mdl_trace_log import TraceLog

from apps.core.utils.utils_tracelogs import TraceLogHelper

class SimpleMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        # One-time configuration and initialization.

    def __call__(self, request):
        # Code to be executed for each request before
        # the view (and later middleware) are called.

        response = self.get_response(request)

        # Code to be executed for each request/response after
        # the view is called.

        return response


import threading
try:
    from django.utils.deprecation import MiddlewareMixin
except ImportError:
    MiddlewareMixin = object


class CoreRequestMiddleware(MiddlewareMixin):
    """
    Provides storage for the "current" request object, so that code anywhere
    in your project can access it, without it having to be passed to that code
    from the view.
    """
    _requests = {}

    def process_request(self, request):
        """
        Store the current request.
        """
        self.__class__.set_request(request)

    def process_response(self, request, response):
        """
        Delete the current request to avoid leaking memory.
        """
        self.__class__.del_request()
        return response

    @classmethod
    def get_request(cls, default=None):
        """
        Retrieve the request object for the current thread, or the optionally
        provided default if there is no current request.
        """
        return cls._requests.get(threading.current_thread(), default)

    @classmethod
    def set_request(cls, request):
        """
        Save the given request into storage for the current thread.
        """
        cls._requests[threading.current_thread()] = request

    @classmethod
    def del_request(cls):
        """
        Delete the request that was stored for the current thread.
        """
        cls._requests.pop(threading.current_thread(), None)


class TraceLogMiddleware(MiddlewareMixin):
    """
    TraceLogMiddleware.
    """
    
    def __call__(self, request):
        response = self.get_response(request)

        trace_log_helper = TraceLogHelper(request)

        trace_log_helper.register_user_tracelog()
        
        return response


    
