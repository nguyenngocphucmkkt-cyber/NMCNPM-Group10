package vn.group10.photos.feature.albums

import org.json.JSONArray
import org.json.JSONObject
import vn.group10.photos.core.*

data class Album(val id: String, val name: String, val createdAt: String, val count: Int,
    val cover: String, val photos: List<String> = emptyList(), val page: Int = 1, val hasMore: Boolean = false)
data class AlbumPage(val items: List<Album>, val page: Int, val hasMore: Boolean)
data class AlbumAction(val path: String, val method: String, val body: String)

class AlbumsRepository(private val api: ApiTransport = ApiTransport()) {
    suspend fun list(page: Int = 1): AlbumPage {
        val json = api.call("albums?page=$page")
        val items = json.getJSONArray("items")
        return AlbumPage((0 until items.length()).map { decode(items.getJSONObject(it)) }, json.getInt("page"), json.getBoolean("hasMore"))
    }
    suspend fun detail(id: String, page: Int = 1) = decode(api.call("albums/$id?page=$page"))
    suspend fun execute(action: AlbumAction): Album? {
        val json = api.call(action.path, action.method, JSONObject(action.body))
        return json.optJSONObject("album")?.let(::decode)
    }
    companion object {
        fun create(name: String, photos: List<String>) = AlbumAction("albums", "POST",
            requestBody().put("name", name.trim()).put("photoIds", JSONArray(photos)).toString())
        fun rename(id: String, name: String) = AlbumAction("albums/$id", "PATCH", requestBody().put("name", name.trim()).toString())
        fun delete(id: String) = AlbumAction("albums/$id", "DELETE", requestBody().toString())
        fun photos(id: String, photos: List<String>, remove: Boolean) = AlbumAction("albums/$id/photos", if (remove) "DELETE" else "POST",
            requestBody().put("photoIds", JSONArray(photos)).toString())
        fun decode(json: JSONObject) = Album(json.getString("albumId"), json.getString("name"), json.getString("createdAt"),
            json.getInt("photoCount"), json.text("coverPhotoId"), json.strings("photoIds"), json.optInt("page", 1), json.optBoolean("hasMore"))
    }
}
