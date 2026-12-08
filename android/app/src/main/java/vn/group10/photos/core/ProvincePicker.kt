package vn.group10.photos.core

import android.content.Context
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import org.json.JSONObject

data class Province(val code: String, val name: String)
fun provinces(context: Context): List<Province> {
    val rows = JSONObject(context.assets.open("provinces.catalog.json").bufferedReader().use { it.readText() }).getJSONArray("provinces")
    return (0 until rows.length()).map { rows.getJSONObject(it).let { row -> Province(row.getString("provinceCode"), row.getString("name")) } }
}
@Composable
fun ProvincePicker(code: String, enabled: Boolean = true, onChange: (String) -> Unit) {
    val context = LocalContext.current
    val rows = remember { provinces(context) }
    var expanded by remember { mutableStateOf(false) }
    OutlinedButton(onClick = { expanded = true }, enabled = enabled) { Text("Tỉnh/thành: " + (rows.find { it.code == code }?.name ?: "Tất cả")) }
    if (expanded) AlertDialog(onDismissRequest = { expanded = false }, title = { Text("Chọn tỉnh/thành") },
        text = {
            LazyColumn(Modifier.heightIn(max = 420.dp)) {
                item { TextButton(onClick = { onChange(""); expanded = false }) { Text("Tất cả") } }
                items(rows) { row -> TextButton(onClick = { onChange(row.code); expanded = false }) { Text(row.name) } }
            }
        }, confirmButton = { TextButton(onClick = { expanded = false }) { Text("Đóng") } })
}
