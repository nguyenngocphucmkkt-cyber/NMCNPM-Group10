package vn.group10.photos.feature.search

import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Clear
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneOffset
import java.time.format.DateTimeFormatter
import vn.group10.photos.core.Province
import vn.group10.photos.core.ProvincePicker

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun CriteriaFields(f: Conditions, enabled: Boolean, edit: (Conditions) -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
        OutlinedTextField(f.description, { edit(f.copy(description = it)) }, enabled = enabled,
            shape = MaterialTheme.shapes.large, label = { Text("Mô tả ảnh") }, singleLine = true, modifier = Modifier.fillMaxWidth())
        OutlinedTextField(f.ocr, { edit(f.copy(ocr = it)) }, enabled = enabled,
            shape = MaterialTheme.shapes.large, label = { Text("Chữ trong ảnh") }, singleLine = true, modifier = Modifier.fillMaxWidth())
        ProvincePicker(f.province, enabled) { edit(f.copy(province = it)) }
        SingleChoiceSegmentedButtonRow(Modifier.fillMaxWidth()) {
            listOf("Ngày tải lên", "Ngày chụp").forEachIndexed { index, label ->
                SegmentedButton(selected = f.captured == (index == 1), enabled = enabled,
                    onClick = { edit(f.copy(captured = index == 1)) }, shape = SegmentedButtonDefaults.itemShape(index, 2)) {
                    Text(label)
                }
            }
        }
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            FilterDateField("Từ ngày", f.from, enabled, Modifier.weight(1f)) { edit(f.copy(from = it)) }
            FilterDateField("Đến ngày", f.to, enabled, Modifier.weight(1f)) { edit(f.copy(to = it)) }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun FilterDateField(label: String, value: String, enabled: Boolean, modifier: Modifier, change: (String) -> Unit) {
    var expanded by rememberSaveable { mutableStateOf(false) }
    OutlinedCard(onClick = { expanded = true }, enabled = enabled, modifier = modifier) {
        Row(Modifier.fillMaxWidth().padding(start = 12.dp), verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) {
            Column(Modifier.weight(1f).padding(vertical = 8.dp)) {
                Text(label, style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                Text(if (value.isEmpty()) "Chọn ngày" else displayFilterDate(value), style = MaterialTheme.typography.bodyMedium)
            }
            IconButton(onClick = { change("") }, enabled = enabled && value.isNotEmpty()) {
                Icon(Icons.Filled.Clear, contentDescription = "Xóa ${label.lowercase()}", modifier = Modifier.size(18.dp))
            }
        }
    }
    if (expanded) {
        val initial = runCatching { LocalDate.parse(value).atStartOfDay().toInstant(ZoneOffset.UTC).toEpochMilli() }.getOrNull()
        val state = rememberDatePickerState(initialSelectedDateMillis = initial)
        DatePickerDialog(onDismissRequest = { expanded = false }, confirmButton = {
            TextButton(enabled = state.selectedDateMillis != null, onClick = {
                state.selectedDateMillis?.let { change(Instant.ofEpochMilli(it).atZone(ZoneOffset.UTC).toLocalDate().toString()) }
                expanded = false
            }) { Text("Chọn") }
        }, dismissButton = { TextButton(onClick = { expanded = false }) { Text("Hủy") } }) {
            DatePicker(state, title = { Text("Chọn ngày", Modifier.padding(start = 24.dp, top = 16.dp)) }, headline = {
                val date = state.selectedDateMillis?.let { Instant.ofEpochMilli(it).atZone(ZoneOffset.UTC).toLocalDate().toString() }
                Text(date?.let(::displayFilterDate) ?: "Chưa chọn ngày", Modifier.padding(start = 24.dp, bottom = 12.dp))
            })
        }
    }
}

fun displayFilterDate(value: String): String = runCatching {
    LocalDate.parse(value).format(DateTimeFormatter.ofPattern("dd/MM/yyyy"))
}.getOrDefault(value)

fun historyLabel(item: HistoryItem, provinces: List<Province>): String {
    val fields = item.criteria ?: return item.label
    return buildList {
        if (fields.description.isNotBlank()) add("Mô tả: ${fields.description}")
        if (fields.ocr.isNotBlank()) add("Chữ: ${fields.ocr}")
        if (fields.province.isNotBlank()) add(provinces.find { it.code == fields.province }?.name ?: "Tỉnh/thành đã chọn")
        if (fields.from.isNotBlank() || fields.to.isNotBlank()) {
            val range = listOfNotNull(fields.from.takeIf { it.isNotBlank() }?.let { "từ ${displayFilterDate(it)}" },
                fields.to.takeIf { it.isNotBlank() }?.let { "đến ${displayFilterDate(it)}" }).joinToString(" ")
            add("${if (fields.captured) "Ngày chụp" else "Ngày tải lên"}: $range")
        }
    }.joinToString(" · ")
}
