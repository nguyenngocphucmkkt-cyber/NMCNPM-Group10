package vn.group10.photos

import java.io.File
import org.json.JSONObject

fun example(path: String): String {
    var directory: File? = File("").absoluteFile
    while (directory != null) {
        val file = File(directory, "contracts/examples/$path.json")
        if (file.isFile) return file.readText()
        directory = directory.parentFile
    }
    error("Không tìm thấy contracts/examples/$path.json")
}
fun exampleJson(path: String) = JSONObject(example(path))
