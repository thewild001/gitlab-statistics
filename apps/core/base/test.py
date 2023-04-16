import os

from django.conf import settings
from django.test import TestCase, override_settings


@override_settings(MEDIA_ROOT=os.path.join(settings.BASE_DIR, 'upload_test'),
                   MEDIA_URL='/upload_test/', USE_TZ=False)
class BaseTest(TestCase):

    def setUp(self):
        pass
