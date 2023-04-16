from django.db import models
from django.conf import settings

from guardian.mixins import GuardianUserMixin

from django.contrib.auth.models import AbstractUser, UserManager
from django.db.models import signals
from guardian.shortcuts import assign_perm

from auditlog.models import AuditlogHistoryField
from auditlog.registry import auditlog

class User(AbstractUser, GuardianUserMixin):
    """ 
    Custom User model.
    """


    history = AuditlogHistoryField()

    owner_id = models.IntegerField(null=True, default=None, blank=True)
    is_enabled = models.BooleanField(default=False, null=False, )
    create_date = models.DateTimeField(auto_now_add=True)
    update_date = models.DateTimeField(null=True, auto_now=True)

    objects = UserManager()

    class Meta:
        swappable = 'AUTH_USER_MODEL'
        

    @property
    def name(self):
        return self.first_name

    @name.setter
    def name(self, x):
        self.first_name = x

    
    def __str__(self):
        return self.get_username()

    @classmethod
    def post_save(cls, sender, instance, **kwargs):
        user = instance
        profile = UserProfile.objects.filter(pk=user.pk, user=user)
        if not user.is_anonymous and not profile:
            try:
                profile = UserProfile.objects.create(pk=user.pk, user=user, owner_id=user.pk)
                assign_perm("change_user", user, user)
                assign_perm("change_userprofile", user, profile)
            except Exception as ex:
                pass


class UserProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    photo = models.ImageField(upload_to='avatar', blank=True)
    address = models.CharField(max_length=255)
    country = models.CharField(max_length=50)
    city = models.CharField(max_length=50)
    
    create_date = models.TimeField(auto_now_add=True)
    update_date = models.TimeField(null=True, auto_now=True)
    owner_id = models.IntegerField(null=True, default=None, blank=True)
    is_disable = models.BooleanField(default=False, null=False, )

    def __str__(self):
        return self.user.first_name + ' Profile'


signals.post_save.connect(User.post_save, User)

auditlog.register(User)