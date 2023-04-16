import requests
from django.conf import settings
from django.http import HttpResponse


class BaseJasperReport(object):

    report_name = ''
    filename = ''
    ext_header = {
        'html': 'text/html',
        'pdf': 'application/pdf',
        'xls': ''
    }

    def __init__(self, extension):
        self.auth = (settings.JASPER_USER, settings.JASPER_PASSWORD)
        self.ext = extension
        # super(BaseJasperReport, self).__init__()

    def get_report(self):
        url = f'{settings.JASPER_URL}/rest_v2/reports/{self.report_name}.{self.ext}'
        # url = '{url}/rest_v2/reports/{report_name}.{extension}'.format(url=settings.JASPER_URL, report_name=self.report_name)
        req = requests.get(url, params=self.get_params(), auth=self.auth)
        return req.content

    def get_download_link(self):
        path = '/path/to/Downloads/report_name.pdf'
        with open(path, "wb") as f:
            f.write(self.get_report())

        return path

    def async_report(self):
        url = f'{settings.JASPER_URL}/rest_v2/reportExecutions'
        #  f'?reportUnitUri={self.report_name}&outputFormat={self.ext}&async=true'
        #resp_header = HttpResponse(content_type='application/json')

        req = requests.post(url, auth=self.auth, json={'reportUnitUri': '/ak/report1', 'outputFormat': 'pdf', 'async': True})
        return req.content


    def get_params(self):
        """
        Este metodo sera implementado por cada uno de nuestros reportes
        """
        raise NotImplementedError

    def render_to_response(self):
        response = HttpResponse(content_type=self.ext_header[self.ext])
        response['Content-Disposition'] = f'attachment; filename="{self.filename}.{self.ext}"'
        response.write(self.get_report())
        return response


class ScoresReport(BaseJasperReport):

    report_name = 'ak/report1'

    def __init__(self, extension):
        self.filename = 'scores_report'
        super().__init__(extension)

    def get_params(self):
        return {}
