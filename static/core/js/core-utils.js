/**
 * Load select2 dinamic.
 * 
 * @param {*} baseUrl 
 * @param {*} el 
 * @param {*} default_value 
 */
function load_select2(baseUrl, el, default_value = false) {

    let url = baseUrl;

    let data_limit = url.split('limit=');
    let items_by_page = (typeof data_limit[1] !== 'undefined') ? data_limit[1] : 100;

    //console.log('items_by_page: ' + items_by_page)

    $(el).select2({
        ajax: {
            url: function(params) {
                return url;
            },
            dataType: 'json',
            delay: 250,
            cache: true,
            allowClear: true,
            data: function(params) {
                let query = {
                    search: params.term,
                    page: params.page,
                }
                return query;
            },
            processResults: function(data, params) {

                //  NO NEED TO PARSE DATA `processResults` automatically parse it.
                page = params.page || 1;
                let offset = (page - 1) * data.count;
                let endCount = offset + data.count;
                let morePages = endCount > data.count;

                return {
                    results: $.map(data.results, function(item) {
                        let _data = (typeof item.name !== 'undefined') ? item.name : (typeof item.text !== 'undefined') ? item.text : 'undefined';
                        let _text = gettext(_data);
                        return { id: item.id, text: _text }

                    }),
                    pagination: {
                        // THE `10` it is the number of records to fetch.
                        more: (page * items_by_page) <= data.count
                            //more: morePages
                    }
                };


            }

        }
    })

    if (default_value && typeof default_value !== 'undefined') {

        if (typeof default_value == "object") {
            // preselected one value
            select2_preselected_one(el, default_value);

        }

        if ($.isArray(default_value)) {
            // preselected multiple values
            select2_preselected_multiple(baseUrl, el, default_value)

        }

    }

}


/**
 * Preselec one value in to select2 element.
 * 
 * @param {*} _select 
 * @param {*} _opt 
 */
function select2_preselected_one(_select, _opt) {

    // create the option and append to Select2
    let _data = (typeof _opt.name !== 'undefined') ? _opt.name : (typeof _opt.text !== 'undefined') ? _opt.text : '';
    let _text = gettext(_data);
    var option = new Option(_text, _opt.id, true, true);
    $(_select).append(option).trigger('change');

    // manually trigger the `select2:select` event
    $(_select).trigger({
        type: 'select2:select',
        params: {
            data: _opt
        }
    });

    // remove malformed options
    if ($(_select).find('option').length >= 1 ) {

        $(_select).find('option').each(function(index, opt) {

            if ($.trim($(opt).html()) === "") {
                $(opt).remove();
                $(_select).trigger('change');
            }

        });

    }

}


/**
 * Preselec multiple values in to select2 element.
 * 
 * @param {*} _url 
 * @param {*} _select 
 * @param {*} _array_ids 
 */
function select2_preselected_multiple(_url, _select, _array_opts) {

    $.each(_array_opts, function(index, opt) {

        // create the option and append to Select2
        let _data = (typeof opt.name !== 'undefined') ? opt.name : (typeof opt.text !== 'undefined') ? opt.text : '';
        let _text = gettext(_data);
        var option = new Option(_text, opt.id, true, true);
        $(_select).append(option).trigger('change');

        // manually trigger the `select2:select` event
        $(_select).trigger({
            type: 'select2:select',
            params: {
                data: opt
            }
        });

    });

    // remove malformed options
    if ($(_select).find('option').length > 1 && $(_select).find('option').length > _array_opts.length) {

        $(_select).find('option').each(function(index, opt) {

            if ($.trim($(opt).html()) === "") {
                $(opt).remove();
                $(_select).trigger('change');
            }

        });

    }

}


/**
 * Confirm action.
 *
 * @param btn_obj
 * @param title
 * @param content
 * @param confirmCallBack
 * @param cancelCallBack
 */
function confirm_action(btn_obj, title, content, confirmCallBack, cancelCallBack) {

    let id = $(btn_obj).parent().attr('data-id');

    // title default value
    let _title = '<b>Está seguro?</b>';
    if (title && typeof title != 'undefined') {
        _title = title;
    }

    // content default value
    let _content = '<span class="text-muted">Esta operación no se puede deshacer.</span>';
    if (content && typeof content != 'undefined') {
        _content = content;
    }


    $('body').confirmation({
        title: _title,
        content: _content,
        html: true,
        popout: true,
        singleton: true,
        selector: '[data-toggle="confirmation"]',
        rootSelector: '[data-toggle="confirmation"]',
        btnOkLabel: '&nbsp;OK ',
        btnOkIconClass: 'fa fa-check',
        btnCancelLabel: '&nbsp;NO ',
        btnCancelIconClass: 'fa fa-times',

        onConfirm: function() {
            // destroy instance of confirm modal
            $('body').confirmation('dispose');

            if (typeof confirmCallBack === 'function') {

                confirmCallBack.call(this, id)

            }
        },

        onCancel: function() {
            // destroy instance of confirm modal
            $('body').confirmation('dispose');

            if (typeof cancelCallBack === 'function') {

                cancelCallBack.call(this, id)

            }

        }
    });

}


/**
 * Disable form submissions if there are invalid fields.
 */
function init_prevent_forms_submit() {

    window.addEventListener('load', function() {
        // Get the forms we want to add validation styles to
        var forms = document.getElementsByClassName('needs-validation');
        // Loop over them and prevent submission
        var validation = Array.prototype.filter.call(forms, function(form) {
            form.addEventListener('submit', function(event) {
                if (form.checkValidity() === false) {
                    event.preventDefault();
                    event.stopPropagation();

                }
                form.classList.add('was-validated');
            }, false);


        });
    }, false);

}


/**
 * Validate form and show errors.
 *
 * @param $form
 * @returns {boolean}
 */
function on_submit_form_validate($form){

    let isValid = true;

    $form.on('submit', function(event){

        event.preventDefault();

        if ($form[0].checkValidity() === false) {
            // If the form is invalid, submit it. The form won't actually submit;
            // display the native HTML5 error messages.
            //event.preventDefault();

            $('<input type="submit">').hide().appendTo($form).click().remove();
            isValid = false;

        }

        $($form).addClass('was-validated');

    });

    // trigger submit event
    $form.submit();


    return isValid;
}


/**
 * Set modal title dinamically.
 *
 * @param $modal
 * @param title
 */
function set_modal_title($modal, title) {

    if (typeof title !== 'undefined'){
        let modal_title = gettext(title);
        $modal.find('.modal-title').html(modal_title);
    }

}


/**
 *
 * Clear modal form.
 *
 * @param $modal
 */
function clear_modal_form($modal) {

    $($modal).find("input, textarea, select")
             .val('')
             .end()
             .find("form").removeClass('was-validated')
             .end();

}


/**
 * createDataTableInstance
 * 
 * @param {*} param0 
 * @returns 
 */
function createDataTableInstance({
    tableSelector, 
    url, 
    additionalParam,
    columns,
    columnDefs,
    order
}) {
    const dataTable = tableSelector.DataTable({
        order:order,
        destroy: true, // Destroy if datatable is exist
        pageLength: 10,
        serverSide: true,
        ajax: {
            url: url,
            data: additionalParam
        },
        columns: columns,
        "columnDefs": columnDefs,
    });

    // Override datatable filter to on change
    $('.dataTables_filter input').unbind().on('change', function() {
        dataTable.search(this.value).draw();    
    });

    return dataTable
}