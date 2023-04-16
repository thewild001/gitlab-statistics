from rest_framework import renderers


class Select2Renderer(renderers.JSONRenderer):
    format = 'select2'

    def render(self, data, accepted_media_type=None, renderer_context=None):

        if data is None:
            return b''

        new_data = data

        # for i, item in enumerate(new_data['results']):
        #     if 'name' in item:
        #         new_data['results'][i]['text'] = item['name']
        #     elif 'username' in item:
        #         new_data['results'][i]['text'] = item['username']

        new_data.update({'pagination': {'more': (data['next'] is not None)}})

        return super().render(
            new_data, accepted_media_type, renderer_context
        )
