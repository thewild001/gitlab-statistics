from django.conf import settings

from django_user_agents.utils import get_user_agent

from apps.core.models.mdl_trace_log import TraceLog
import logging

logger = logging.getLogger(__name__)



class TraceLogHelper():
    """ 
    Class to manage the traces of user.
    """

    def __init__(self, request=None):
        from apps.core.middleware import CoreRequestMiddleware
        core_request = CoreRequestMiddleware.get_request()
        self.request = core_request if request is None else request
        self.user_agent = get_user_agent(self.request)



    def register_user_tracelog(self):
        """ 
        Register the traces of user.
        """

        http_referer = self.get_http_referer()

        # logger.info(http_referer)
        
        tracelog_obj = None
        if self.request.user.is_authenticated:
            action = self.get_user_action()
            device = self.get_device()
            device_type = self.user_agent.device.family
            browser = self.user_agent.browser.family
            browser_version = self.user_agent.browser.version_string
            os = self.user_agent.os.family
            os_version = self.user_agent.os.version_string
            remote_addr = self.get_remote_addr()
            http_referer = self.get_http_referer()
            
            tracelog_obj = TraceLog.objects.create(user=self.request.user,
                                    action=action,
                                    device=device,
                                    device_type=device_type,
                                    browser=browser,
                                    browser_version=browser_version,
                                    os=os,
                                    os_version=os_version,
                                    remote_addr=remote_addr,
                                    http_referer=http_referer
                                    )

        return tracelog_obj



    def get_user_action(self):
        """
        Get user action.
        """

        action = ''
        _method = self.request.method

        if _method == 'POST':
            action = 'create'
        elif _method == 'PUT' or _method == 'PATCH':
            action = 'update'
        elif _method == 'GET':
            action = 'view'
        elif _method == 'DELETE':
            action = 'delete'
        
        return action



    def get_device(self):
        """
        Get device.
        """

        # Get device type by useragent
        if self.user_agent.is_mobile:
            return 'Mobile'
        elif self.user_agent.is_tablet:
            return 'Tablet'
        elif self.user_agent.is_pc:
            return 'PC'
        elif self.user_agent.is_bot:
            return 'Bot'
        else:
            return 'Unknown'


    def get_remote_addr(self):
        """
        Get remote address.
        """

        # In case there is no proxy, return the original address
        if not self.request.headers.get("X-Forwarded-For"):
            return self.request.META.get("REMOTE_ADDR")

        # In case of proxy, set 'original' address
        remote_addr: str = self.request.headers.get("X-Forwarded-For").split(",")[0]

        # Remove port number from remote_addr
        if "." in remote_addr and ":" in remote_addr:  # IPv4 with port (`x.x.x.x:x`)
            remote_addr = remote_addr.split(":")[0]
        elif "[" in remote_addr:  # IPv6 with port (`[:::]:x`)
            remote_addr = remote_addr[1:].split("]")[0]

        return remote_addr


    def get_http_referer(self):
        """
        Get http referer.
        """
        return self.request.META.get('HTTP_REFERER')


