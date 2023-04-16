function actionLote(table, url, el) {
    if (confirm('Are you sure?')) {
        let val = $(el).parent().parent().find("#action-lote").val()
        let items = []
        if (val == 'delete') {
            table.rows({
                selected: true
            }).every(function () {
                items.push(this.data().id)
            })

            if (items.length > 0) {
                let data = {
                    items: items
                };

                $.ajax({
                    url: url,
                    method: "POST",
                    contentType: 'application/json',
                    data: JSON.stringify(data)
                }).done(function (data) {
                    table.ajax.reload();
                    show_successful_msg()
                })
            }
        }
    }
}

function batchSelectOption() {
    return '<div class="input-group">' +
        '<select id="action-lote" class="form-control bg-light border-0 small select-actions">' +
        '<option value="0">' + gettext('Select an option') + '</option>' +
        '<option value="delete">' + gettext('Delete selected items') + '</option></select>' +
        '<div class="input-group-append">' +
        '        <button id="btn-execute-actions" class="btn btn-primary" type="button">' +
        '          ' + gettext('Apply') + '' +
        '        </button>' +
        '      </div>' +
        '</div>';
}

function loadBtnBatchAction(parent, table, url) {
    $(parent).find('#btn-execute-actions').on('click', function () {
        actionLote(table, url, this)
    })

}

function load_checkbox(parent, table) {
    let el = $(parent).find('#head-checkbox');
    $(el).on('click', function () {
        if (this.checked)
            table.rows().select()
        else
            table.rows().deselect()
    });

    table.on('draw.dt', function () {
        $(parent).find('#head-checkbox').prop('checked', false);
    });
}