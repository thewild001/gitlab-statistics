import csv
import xlwt
import os
from os import path

from weasyprint import HTML, CSS
from weasyprint.fonts import FontConfiguration

from django.http import HttpResponse
from django.core.files import File
from django.template.loader import render_to_string
from django.template.defaultfilters import slugify

from apps.core.utils.utils_sentry import send_sentry_error


def export_data_to_csv(headers, data, file_name):

    response = HttpResponse(content_type='text/csv')

    file_name = file_name if file_name else 'export-data'

    response['Content-Disposition'] = 'attachment; filename="'+file_name+'.csv"'

    writer = csv.writer(response)

    if len(headers) > 0 and len(data) > 0:
        writer.writerow(headers)

        for d in data:
            writer.writerow(d)

    return response


def generate_pdf(query_data, template, file_name):

    try:

        html_string = render_to_string(template, {'data': query_data})

        html = HTML(string=html_string)

        ROOT_DIR = os.getcwd()
        PDF_DIR = f"{ROOT_DIR}/server/upload/procedure_docs"
        PDF_PATH = PDF_DIR + '/' + file_name

        if not path.exists(PDF_DIR):
            os.makedirs(PDF_DIR)

        # output pdf file
        html.write_pdf(target=PDF_PATH)

        return PDF_PATH

    except Exception as ex:
        send_sentry_error(ex)


def generate_xls(columns, rows, file_name):
    try:
        wb = xlwt.Workbook(encoding='utf-8')
        ws = wb.add_sheet('Hoja1') # this will make a sheet named

        # Sheet header, first row
        row_num = 0
        font_style = xlwt.XFStyle()
        font_style.font.bold = True

        for col_num in range(len(columns)):
            ws.write(row_num, col_num, columns[col_num], font_style) # at 0 row 0 column

        # Sheet body, remaining rows
        font_style = xlwt.XFStyle()

        for row in rows:
            row_num += 1
            for col_num in range(len(row)):
                ws.write(row_num, col_num, row[col_num], font_style)

        PATH = "./server/upload/"+file_name+".xls"
        wb.save(PATH)
        return PATH

    except Exception as ex:
        send_sentry_error(ex)


def generate_document_pdf(template, data, file_name, instance):

    file_path = generate_pdf(data, template, file_name)

    if path.exists(file_path):

        with open(file_path, 'rb') as f:
            myfile = File(f)

            if instance:
                instance.doc.save(file_name, myfile)

            # remove file after upload to model
            os.remove(file_path)

        myfile.closed
