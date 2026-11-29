from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver

from apps.core.models.mdl_trace_log import TraceLog

from apps.core.utils.utils_tracelogs import TraceLogHelper
import logging

logger = logging.getLogger(__name__)

@receiver(user_logged_in)
def tracelog_user_logged_in(sender, request, user, **kwargs):
    # Código para registrar información del usuario que inició sesión
    logger.info('*******user_logged_in********')
    logger.info(request)
    trace_log_helper = TraceLogHelper(request)

    trace_log_helper.register_user_tracelog()