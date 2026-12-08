package vn.group10.photos.feature.library.data

import android.content.ContentResolver
import android.net.Uri
import android.provider.OpenableColumns
import java.io.FileNotFoundException
import java.io.InputStream
import vn.group10.photos.feature.library.model.SelectedFile

/** Đọc byte ảnh do trình chọn tệp của hệ thống cấp quyền tạm; sourceKey là content Uri dạng chuỗi. */
class ContentUriUploadSource(private val resolver: ContentResolver) : UploadSource {
    override fun open(sourceKey: String): InputStream =
        resolver.openInputStream(Uri.parse(sourceKey)) ?: throw FileNotFoundException("Không mở được ảnh đã chọn")

    /** Lấy tên hiển thị và kích thước để giữ chỗ quota trước khi truyền byte. */
    fun describe(uri: Uri): SelectedFile? {
        resolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME, OpenableColumns.SIZE), null, null, null)?.use { cursor ->
            if (!cursor.moveToFirst()) return null
            val name = cursor.getString(0) ?: return null
            val size = if (cursor.isNull(1)) return null else cursor.getLong(1)
            if (size <= 0) return null
            return SelectedFile(uri.toString(), name, size)
        }
        return null
    }
}
