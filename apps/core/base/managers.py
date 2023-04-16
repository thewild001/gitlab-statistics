from django.db import models

class CommonManager(models.Manager):

    def __init__(self, ignore_disable):
        super().__init__()
        self.ignore_disable = ignore_disable

    def get_queryset(self):
        return super().get_queryset()
        # if not self.ignore_disable:
        #     return super().get_queryset().filter(is_disable=False)
        # else:
        #     return super().get_queryset()