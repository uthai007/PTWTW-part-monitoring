function toggleEdit(id) {
  var row = document.getElementById('edit-' + id);
  if (row) row.classList.toggle('hidden');
}

function filterTable(inputId, tableId) {
  var filter = document.getElementById(inputId).value.toLowerCase();
  var table = document.getElementById(tableId);
  if (!table) return;
  var rows = table.tBodies[0].rows;
  for (var i = 0; i < rows.length; i++) {
    var row = rows[i];
    if (row.classList.contains('edit-row')) continue;
    var text = row.textContent.toLowerCase();
    var show = text.indexOf(filter) !== -1;
    row.style.display = show ? '' : 'none';
    var editRow = document.getElementById(row.id.replace('row-', 'edit-'));
    if (editRow && !show) editRow.classList.add('hidden');
  }
}
