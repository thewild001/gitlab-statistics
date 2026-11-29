import os
import json
from stat import *
from datetime import datetime
import subprocess
import mimetypes
import urllib

from django.conf import settings
from django.core.files.storage import Storage, FileSystemStorage
from django.core.exceptions import ImproperlyConfigured, ObjectDoesNotExist, FieldError
from django.views.decorators import http
from django.http import HttpResponse, JsonResponse
from django.utils.encoding import smart_str
from django.shortcuts import redirect
from django.urls import reverse
from django.contrib import messages
from django.core.signals import request_started, request_finished
from django.dispatch import receiver

from minio import Minio
from minio.helpers import is_valid_bucket_name
from minio.error import (InvalidBucketError, BucketAlreadyOwnedByYou, ResponseError, NoSuchBucket, BucketNotEmpty, InvalidArgumentError)
import logging

logger = logging.getLogger(__name__)




class MinioStorageHandler():
    """ 
    Class to manage files that will be stored on minio server.
    """

    def __init__(self, client=None, fs=None ):

        self.client = minio_client() if client is None else client
             
        self.fs = FileSystemStorage() if fs is None else fs

        mimetypes.init()

        self.default_storages = {
            'images': ['jpg', 'jpe', 'jpeg', 'png', 'gif'],
            'documents': ['doc', 'docx', 'pdf', 'xls', 'xlsx', 'txt', 'odt'],
            'sounds': ['mp3', 'ogg'],
            'videos': ['mpg', 'mp4', 'mkv', 'avi'],
            'others': '',
        }


    def create_bucket(self, bucket_name=None):
        """ 
        Create a bucket (storage) in to minio server.
        """

        try:
            if is_valid_bucket_name(bucket_name, False) and not self.client.bucket_exists(bucket_name):
                self.client.make_bucket(bucket_name, location="us-east-1")

        except InvalidBucketError as err:
            logger.info(err)
            pass

        except BucketAlreadyOwnedByYou as err:
            logger.info(err)
            pass


    def list_buckets(self):
        """ 
        List all buckets storaged on minio server.
        """

        buckets = []
        try:
            buckets = self.client.list_buckets()

        except ResponseError as err:
            logger.info(err)
            pass

        return buckets


    def list_objects(self, bucket_name=None, prefix=None, recursive=True):
        """ 
        List objects in the given bucket.
        """

        result = []
        try:
            if bucket_name and self.client.bucket_exists(bucket_name):
                objects = self.client.list_objects(bucket_name, prefix, recursive)
                
                result = self._get_objects_data(objects)


        except NoSuchBucket as err:
            logger.info(err)
            pass

        except ResponseError as err:
            logger.info(err)
            pass

        return result


    def list_objects_v2(self, bucket_name, prefix=None, recursive=True, start_after=''):
        """ 
        List objects in the given bucket using the List objects V2 API.
        """

        result = []
        try:
            if bucket_name and self.client.bucket_exists(bucket_name):
                objects = self.client.list_objects_v2(bucket_name, prefix, recursive, start_after)

                result = self._get_objects_data(objects)

        except NoSuchBucket as err:
            logger.info(err)
            pass

        except ResponseError as err:
            logger.info(err)
            pass

        return result

    
    def list_all_objects(self):
        """ 
        List objects storaged on minio server.
        """

        buckets = self.list_buckets()

        all_objects = []
        total = 0
        for bucket in buckets:
            bucket_name = bucket.name

            list_objects = self.client.list_objects(bucket_name, prefix=None, recursive=True)

            result = self._get_objects_data(list_objects)
            total += len(result)
            data = {'name': bucket_name, 'cant_objects': len(result), 'objects': result }

            all_objects.append(data)
        

        return all_objects, total 



    def _get_objects_data(self, list_objects=[]):

        result = []
        for obj in list_objects:
            file_path = obj.object_name
            last_modified = obj.last_modified.strftime("%Y-%m-%d %H:%M:%S")
            filename = file_path.split('/')[-1]

            """ if filename == file_path:
                file_path = ' - ' """

            data = {
                'filename': filename,
                'file_path': file_path,
                'last_modified': last_modified,
                'size': obj.size,
                'size_mb': f"{self.convert_to_mb(obj.size)} MB" 
                
            }

            result.append(data)

        return result


    def convert_to_mb(self, _bytes=None):
        """ 
        Convert bytes (b) to megabytes (mb)
        """

        result = 0
        if _bytes:
            result = _bytes / 1024 / 1024

        return round(result, 2)




    def upload_object(self, bucket_name=None, object_name=None, file_path=None):

        try:
            if bucket_name and object_name and file_path and self.client.bucket_exists(bucket_name):
                self.client.fput_object(bucket_name, object_name, file_path)

        except NoSuchBucket as err:
            logger.info(err)
            pass 

        except ResponseError as err:
            logger.info(err)
            pass
            


    def delete_bucket(request, bucket_name=None):
        """ 
        Delete a bucket.
        """
    

        try:
            if bucket_name and self.client.bucket_exists(bucket_name):
                self.client.remove_bucket(bucket_name)

        except NoSuchBucket as err:
            logger.info(err)
            pass

        except BucketNotEmpty as err:
            logger.info(err)
            pass

        except ResponseError as err:
            logger.info(err)
            pass


    def configure_storage(self):
        """ 
        Configure file system storage for minio server.
        """

        default_buckets = list(self.default_storages.keys())

        for bucket in default_buckets:

            try:

                self.create_bucket(bucket)
                
                bucket_path = os.path.join(settings.MEDIA_ROOT, str(bucket))
                if os.path.exists(bucket_path) and not os.access(bucket_path, os.W_OK):
                    cmd = f"chmod 777 -R {bucket_path}"
                    subprocess.call(cmd, shell=True)

            except PermissionError as err:
                logger.info(err)
                
    
    def file_storage(self, extension):
        """ 
        Return the correct storage by file extension.
        """

        storage = 'others'
        for (bucket, allowed_ext) in self.default_storages.items():
            if extension in list(allowed_ext):
                storage = bucket

        return storage


    def get_available_name(self, name, max_length=None):
        """
        Return a filename that's free on the target storage system and
        available for new content to be written to.
        """
        dir_name, file_name = os.path.split(name)
        file_root, file_ext = os.path.splitext(file_name)
        # If the filename already exists, add an underscore and a random 7
        # character alphanumeric string (before the file extension, if one
        # exists) to the filename until the generated filename doesn't exist.
        # Truncate original name if required, so the new filename does not
        # exceed the max_length.
        while os.path.exists(name) or (max_length and len(name) > max_length):
            # file_ext includes the dot.
            name = os.path.join(dir_name, "%s_%s%s" % (file_root, get_random_string(7), file_ext))
            if max_length is None:
                continue
            # Truncate file_root if max_length exceeded.
            truncation = len(name) - max_length
            if truncation > 0:
                file_root = file_root[:-truncation]
                # Entire file_root was truncated in attempt to find an available filename.
                if not file_root:
                    raise SuspiciousFileOperation(
                        'Storage can not find an available filename for "%s". '
                        'Please make sure that the corresponding file field '
                        'allows sufficient "max_length".' % name
                    )
                name = os.path.join(dir_name, "%s_%s%s" % (file_root, get_random_string(7), file_ext))

        return name


    def storage_path(self, filename):
        """ 
        Get the file path to store in minio server.
        Example: file will be uploaded to:
        MEDIA_ROOT/<file_type>/<current_date>/<filename>
        """

        self.configure_storage()
        
        ext = filename.split('.')[-1].lower()

        storage = self.file_storage(ext)

        now = datetime.now()  # current date
        current_date = now.strftime("%Y/%m/%d")

        valid_filename = Storage.generate_filename(self.fs, filename)

        storage_file_path = f'{storage}/{current_date}/{valid_filename}'

        #storage_file_path = self.get_available_name(temp_storage_file_path, max_length=None)

        return storage_file_path


    def uploaded_files_from_request(self, request=None):
        """
        Get uploaded files from client.
        """

        uploaded_files = []
        if request:
            files = request.FILES
            cant_files = len(files)
                
            if cant_files > 0:
                for (field, uploaded_file) in files.items():
                    # upload data file
                    filename = uploaded_file.name
                    size = uploaded_file.size
                    content_type = uploaded_file.content_type
                    content = uploaded_file.file

                    valid_name = Storage.get_valid_name(Storage, filename)
                    
                    # minio storage file path
                    minio_handler = MinioStorageHandler()
                    storage_file_path = minio_handler.storage_path(valid_name)
                    extension = filename.split('.')[-1].lower()
                    storage = minio_handler.file_storage(extension)

                    all_extensions = mimetypes.guess_all_extensions(content_type, strict=True)
                    
                    data = {'form_field_name': field,
                            'original_filename': filename,
                            'valid_filename': valid_name,
                            'size': size,
                            'content_type': content_type,
                            'content': content,
                            'storage': storage,
                            'storage_file_path': storage_file_path,
                            'extension': extension,
                            'all_extensions': all_extensions
                            }

                    uploaded_files.append(data)

            
        return  uploaded_files


    def save_storage_uploaded_files(self, uploaded_files=None):
        """
        Store uploaded files from client in to minio server storage.
        """

        if uploaded_files and len(uploaded_files) > 0:
            for file_data in uploaded_files:
                    # save uploaded file in to correct storage
                    self.fs.save(file_data['storage_file_path'], file_data['content'])

    
    def save_storage_path(self, storage_file_path, content=None):
        """
        Store file in to minio server storage.
        """

        storage_file_path = self.get_available_name(storage_file_path, max_length=None)

        self.fs.save(storage_file_path, content)

                

def minio_storage_path(instance, filename):
    """
    Files will be uploaded to:
    MEDIA_ROOT/<file_type>/<current_date>/<filename>
    """

    minio_handler = MinioStorageHandler()
    
    return minio_handler.storage_path(filename)


""" def minio_listen_request_finished(sender, **kwargs):
    logger.info("Request finished !!!")

request_finished.connect(minio_listen_request_finished, dispatch_uid="minio_listen_request_finished_id")


def minio_listen_request_started(sender, **kwargs):
    logger.info('\n')
    logger.info("Request is started !!!")
    
request_started.connect(minio_listen_request_started, dispatch_uid="minio_listen_request_started_id")
 """



_NoValue = object()

def get_setting(name, default=_NoValue):
    
    result = getattr(settings, name, default)

    if result is _NoValue:
        logger.info(f"Attr {name} : {_NoValue}")
        raise ImproperlyConfigured
    else:
        return result       


def minio_client():
    """ Minio Client Instance """

    endpoint = get_setting("MINIO_STORAGE_ENDPOINT")
    access_key = get_setting("MINIO_STORAGE_ACCESS_KEY")
    secret_key = get_setting("MINIO_STORAGE_SECRET_KEY")
    secure = get_setting("MINIO_STORAGE_USE_HTTPS", False)

    try:

        client = Minio(endpoint, 
                   access_key=access_key,
                   secret_key=secret_key,
                   secure=secure)

        return client

    except ResponseError as err:
        logger.info(err)
        pass


##################### VIEWS BASED ON FUNCTIONS #################### 

@http.require_safe
def minio_download_object(request, bucket_name=None, object_name=None):

    minio_handler = MinioStorageHandler()
    client = minio_handler.client
    
    temp_path_name = f"/tmp/{object_name}"

    if os.path.exists(temp_path_name):
        os.unlink(temp_path_name)


    full_path = os.path.join(settings.MEDIA_ROOT, bucket_name, object_name)
    if not os.path.exists(full_path):
        object_data = get_data_object_by_filename(bucket_name, object_name)
        object_name = object_data['file_path']


    # Get a full object and prints the original object stat information.
    try:
        obj = client.fget_object(bucket_name, object_name, temp_path_name)
        
        # mimetype = obj.content_type
        # last_modified = obj.last_modified
        # metadata = obj.metadata
        size = obj.size

        fl = open(temp_path_name, 'rb')

        response = HttpResponse(fl, content_type='application/octet-stream')
        response['Content-Disposition'] = 'attachment; filename=%s' % smart_str(object_name)
        response['X-Sendfile'] = smart_str(temp_path_name)
        response['Content-Length'] = size

        fl.close()

        return response

    except ResponseError as err:
        logger.info(err)
        pass




@http.require_POST
def minio_create_bucket(request, bucket_name=None):
    """ Create a bucket in minio server """

    minio_handler = MinioStorageHandler()
    client = minio_handler.client

    try:
        client.make_bucket(bucket_name, location="us-east-1")
        return JsonResponse({'msg':'Operation has been completed!'}, safe=False)
        
    except BucketAlreadyOwnedByYou:
        msg = f"you have already created {bucket_name}"
        return JsonResponse({'msg': msg}, safe=False)

    except ResponseError as err:
        logger.info(err)
        pass


@http.require_safe
def minio_list_buckets(request):
    """ List all bucket storaged in minio server """

    minio_handler = MinioStorageHandler()
    client = minio_handler.client

    try:
        buckets = client.list_buckets()

        response_data = []

        for bucket in buckets:
            data = {'bucket_name': bucket.name, 'creation_date': bucket.creation_date}
            response_data.append(data)

        return JsonResponse(response_data, safe=False)

    except ResponseError as err:
        logger.info(err)
        pass


@http.require_safe
def minio_list_all_objects(request):

    minio_handler = MinioStorageHandler()
    client = minio_handler.client

    try:
        buckets = client.list_buckets()

        response_data = []

        for bucket in buckets:
            bucket_name = bucket.name

            list_objects = client.list_objects(bucket_name, prefix=None, recursive=True)
            data = get_data_objects(list_objects)
            _data = {'bucket': bucket_name, 'objects': data}

            response_data.append(_data)

        return JsonResponse(response_data, safe=False)

    except ResponseError as err:
        logger.info(err)
        pass


def convert_to_mb(_bytes=None):
        """ 
        Convert bytes (b) to megabytes (mb)
        """

        result = 0
        if _bytes:
            result = _bytes / 1024 / 1024

        return round(result, 2)


def get_data_objects(list_objects):

    result = []
    for obj in list_objects:
        file_path = obj.object_name
        last_modified = obj.last_modified.strftime("%Y-%m-%d %H:%M:%S")
        filename = file_path.split('/')[-1]

        """ if filename == file_path:
            file_path = ' - ' """

        data = {
            'filename': filename,
            'file_path': file_path,
            'last_modified': last_modified,
            'size': obj.size,
            'size_mb': f"{convert_to_mb(obj.size)} MB" 
            
        }

        result.append(data)

    return result


def get_data_object_by_filename(bucket_name=None, object_name=None):

    minio_handler = MinioStorageHandler()
    
    list_objects = minio_handler.list_objects(bucket_name, prefix=None, recursive=True)
    data = {}
    for obj in list_objects:
        
        if object_name == obj['filename']:
            data = obj
            break

    return data


def get_full_path_object(bucket_name=None, object_name=None):
    """ 
    Return the full path of object.
    """
            
    object_data = get_data_object_by_filename(bucket_name, object_name)
    full_path = os.path.join(settings.MEDIA_ROOT, bucket_name, object_data['file_path'])
    
    return full_path


def minio_force_remove_object(bucket_name=None, object_name=None):
    """ 
    Force remove an object.
    """
    
    full_path = get_full_path_object(bucket_name, object_name)
    if not os.path.exists(full_path):
        object_data = get_data_object_by_filename(bucket_name, object_name)
        object_name = object_data['file_path']
        full_path = os.path.join(settings.MEDIA_ROOT, bucket_name, object_name)

    if os.path.exists(full_path):
        os.unlink(full_path)
    


def minio_remove_object(request, bucket_name=None, object_name=None):
    """
    Remove an object from the bucket.
    """

    minio_handler = MinioStorageHandler()
    client = minio_handler.client

    full_path = os.path.join(settings.MEDIA_ROOT, bucket_name, object_name)
    if not os.path.exists(full_path):
        object_data = get_data_object_by_filename(bucket_name, object_name)
        object_name = object_data['file_path']

    try:

        client.remove_object(bucket_name, object_name)
        msg = 'The selected item has been removed successfull.'
        messages.success(request, msg)
        

    except ResponseError as err:
        logger.info(err)
        # force remove via filesystem
        minio_force_remove_object(bucket_name, object_name)
        msg = 'The selected item has been removed successfull.'
        messages.warning(request, msg)
        pass

    return redirect('core:storage_bucket', bucket=bucket_name)


@http.require_safe
def minio_list_objects_by_bucket(request, bucket_name=None):

    minio_handler = MinioStorageHandler()
    client = minio_handler.client

    try:

        list_objects = client.list_objects(bucket_name, prefix=None, recursive=True)
        data = get_data_objects(list_objects)
        _data = {'bucket': bucket_name, 'objects': data}

        response_data.append(_data)

        return JsonResponse(response_data, safe=False)

    except ResponseError as err:
        logger.info(err)
        pass


def minio_delete_bucket(request, bucket_name=None):

    minio_handler = MinioStorageHandler()
    client = minio_handler.client

    try:
        client.remove_bucket(bucket_name)

        return JsonResponse({'msg':'Operation has been completed!'}, safe=False)

    except NoSuchBucket:
        msg = f"bucket {bucket_name} does not exist"
        return JsonResponse({'msg': msg}, safe=False)

    except BucketNotEmpty:
        msg = f"bucket {bucket_name} is not empty"
        return JsonResponse({'msg': msg}, safe=False)

    except ResponseError as err:
        logger.info(err)
        pass


@http.require_safe
def minio_bucket_policy(request, bucket_name=None):

    minio_handler = MinioStorageHandler()
    client = minio_handler.client

    try:
        policy = client.get_bucket_policy(bucket_name)
        policy = json.loads(policy)
        policy = json.dumps(policy, ensure_ascii=False, indent=2)

        return JsonResponse({'policy': policy}, safe=False)
        
    except NoSuchBucket:
        msg = f"bucket {bucket_name} does not exist"
        return JsonResponse({'msg': msg}, safe=False)

    except NoSuchBucketPolicy:
        msg = f"bucket {bucket_name} has no policy"
        return JsonResponse({'msg': msg}, safe=False)

    except ResponseError as err:
        logger.info(err)
        pass

#messages.debug(request, '%s SQL statements were executed.' % count)
#messages.info(request, 'Three credits remain in your account.')
#messages.success(request, 'Profile details updated.')
#messages.warning(request, 'Your account expires in three days.')
#messages.error(request, 'Document deleted.')

def remove_object_json(request, bucket_name=None, object_name=None):
    
    minio_handler = MinioStorageHandler()
    client = minio_handler.client

    full_path = os.path.join(settings.MEDIA_ROOT, bucket_name, object_name)
    if not os.path.exists(full_path):
        object_data = get_data_object_by_filename(bucket_name, object_name)
        object_name = object_data['file_path']

    try:

        client.remove_object(bucket_name, object_name)
        return JsonResponse({'msg': 'Operation has been completed successfull.'}, safe=False)
       

    except ResponseError as err:
        logger.info(err)
        # force remove via filesystem
        minio_force_remove_object(bucket_name, object_name)
        return JsonResponse({'result': err}, safe=False)
        pass

def storage_upload_json(request):

    minio_handler = MinioStorageHandler()
    results = []
    referer = request.headers['referer']

    try:

        uploaded_files = minio_handler.uploaded_files_from_request(request)
        minio_handler.save_storage_uploaded_files(uploaded_files)
        
        if request.is_ajax() and len(request.FILES) > 0: 
            
            for file_data in uploaded_files:
                
                result = {}
                result['name'] = file_data['original_filename']
                result['type'] = file_data['content_type']
                result['size'] = file_data['size']
                
                storage = minio_handler.file_storage(file_data['extension'])
                download_object_url = reverse("core:minio_download_object", kwargs={'bucket_name': storage, 'object_name': file_data['valid_filename']})
                delete_object_url = reverse("core:remove_object_json", kwargs={'bucket_name': storage, 'object_name': file_data['valid_filename']})
                    
                # descomentar para permitir forzar la descargar desde la vista
                result['url'] = download_object_url
                result['deleteUrl'] = delete_object_url
                
                results.append(result)

        return JsonResponse({'files': results}, safe=False)

    except Exception as err:

            if request.is_ajax():
                result = {}
                result['error'] = 'Failed to store uploaded file.'
                return JsonResponse({'files': results}, safe=False)

            pass

    #return redirect(referer)



def minio_storage_upload(request):

    minio_handler = MinioStorageHandler()
    
    if len(request.FILES) > 0: 

        try:
            uploaded_files = minio_handler.uploaded_files_from_request(request)
            minio_handler.save_storage_uploaded_files(uploaded_files)

            messages.success(request, 'Operation has been completed successfull.')
            

        except Exception as err:

            messages.error(request, err)
            pass
    

    return redirect('core:storage')

        
############################ MinioStorageMiddleware ############################

class MinioStorageMiddleware:
    """ 
    Middleware for store in minio server the files send from client.
    """

    def __init__(self, get_response):
        self.get_response = get_response
        # One-time configuration and initialization.

    def __call__(self, request):
        # Code to be executed for each request before
        # the view (and later middleware) are called.

        uploaded_files = []
        minio_handler = MinioStorageHandler()
        
        if request.is_ajax() and len(request.FILES) > 0: #request.is_ajax() and len(request.FILES) > 0
            
            uploaded_files = minio_handler.uploaded_files_from_request(request)



        response = self.get_response(request)

        # Code to be executed for each request/response after
        # the view is called.
        
        if len(uploaded_files) > 0 : # request.is_ajax() and len(request.FILES) > 0 
            minio_handler.save_storage_uploaded_files(uploaded_files)
                


        return response

###################################################################################
