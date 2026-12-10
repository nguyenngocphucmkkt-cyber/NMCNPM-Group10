package vn.group10.photos.feature.library

import java.io.ByteArrayInputStream
import java.io.FileNotFoundException
import java.io.IOException
import java.io.InputStream
import java.util.UUID
import kotlinx.coroutines.test.runTest
import okhttp3.OkHttpClient
import okhttp3.mockwebserver.MockResponse
import okhttp3.mockwebserver.MockWebServer
import org.json.JSONObject
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import vn.group10.photos.exampleJson
import vn.group10.photos.feature.library.data.ApiLibraryRepository
import vn.group10.photos.feature.library.data.UploadSource
import vn.group10.photos.feature.library.model.LibraryResult
import vn.group10.photos.feature.library.model.SelectedFile
import vn.group10.photos.feature.library.model.UploadItemStatus
import vn.group10.photos.feature.library.model.UploadSession

/**
 * Repository HTTP với MockWebServer (máy chủ GIẢ), body lấy từ contracts/examples/library để
 * đối chiếu consumer với hợp đồng. Không chứng minh API thật qua ngrok.
 * Cần testImplementation org.json:json vì android.jar chỉ có stub của org.json trong unit test.
 */
class ApiLibraryRepositoryTest {
    private lateinit var server: MockWebServer
    private lateinit var repository: ApiLibraryRepository

    private fun example(name: String): JSONObject {
        return exampleJson("library/$name")
    }

    private fun respond(name: String) {
        val example = example(name)
        server.enqueue(MockResponse().setResponseCode(example.getInt("status")).setBody(example.getJSONObject("body").toString()))
    }

    @Before
    fun setUp() {
        server = MockWebServer().apply { start() }
        repository = ApiLibraryRepository(OkHttpClient.Builder().retryOnConnectionFailure(false).build(), server.url("/v1/")) { null }
    }

    @After
    fun tearDown() = server.shutdown()

    private val session = UploadSession(
        "11111111-1111-4111-8111-111111111111",
        listOf(UploadSession.Entry("22222222-2222-4222-8222-222222222222", "uri:a", "bien.jpg", 1024)),
    )

    @Test
    fun `reserve sends contract body and parses batch`() = runTest {
        respond("libraryReserveUpload.success")
        val result = repository.reserve(session) as LibraryResult.Ok
        val request = server.takeRequest()
        assertEquals("/v1/uploads", request.path)
        val body = JSONObject(request.body.readUtf8())
        assertEquals(session.requestId, body.getString("requestId"))
        assertEquals(1024, body.getJSONArray("items").getJSONObject(0).getLong("sizeBytes"))
        assertEquals(UploadItemStatus.PENDING, result.value.items.single().status)
        assertEquals(1024L, result.value.quota.reservedBytes)
    }

    @Test
    fun `upload streams exact bytes with content length`() = runTest {
        respond("libraryUploadItem.success")
        val bytes = ByteArray(1024) { it.toByte() }
        val result = repository.uploadItem(session, session.entries[0], "image/jpeg", UploadSource { ByteArrayInputStream(bytes) })
        val request = server.takeRequest()
        assertEquals("PUT", request.method)
        assertEquals("/v1/uploads/${session.requestId}/items/${session.entries[0].itemId}", request.path)
        assertEquals("image/jpeg", request.getHeader("Content-Type"))
        assertEquals("1024", request.getHeader("Content-Length"))
        assertTrue(request.body.readByteArray().contentEquals(bytes))
        assertEquals("33333333-3333-4333-8333-333333333333", (result as LibraryResult.Ok).value.photoId)
    }

    @Test
    fun `error body is parsed with retryable flag`() = runTest {
        respond("libraryUploadItem.error")
        val result = repository.uploadItem(session, session.entries[0], "image/jpeg", UploadSource { ByteArrayInputStream(ByteArray(1024)) })
        val failure = result as LibraryResult.Failure
        assertEquals("UPLOAD_ITEM_NOT_FOUND", failure.error.code)
        assertEquals(404, failure.httpStatus)
    }

    @Test
    fun `photo list url quota parse contract examples`() = runTest {
        respond("libraryListPhotos.success")
        respond("libraryGetPhotoUrl.success")
        respond("libraryGetQuota.success")
        respond("libraryGetPhoto.error")
        val page = (repository.listPhotos(null, 30) as LibraryResult.Ok).value
        assertEquals("bien.jpg", page.items.single().name)
        assertNull(page.nextCursor)
        assertEquals("/v1/photos?limit=30", server.takeRequest().path)
        val url = (repository.photoUrl("33333333-3333-4333-8333-333333333333", "original") as LibraryResult.Ok).value
        assertTrue(url.url.startsWith("https://"))
        assertEquals("/v1/photos/33333333-3333-4333-8333-333333333333/url?variant=original", server.takeRequest().path)
        assertEquals(104857600L, (repository.quota() as LibraryResult.Ok).value.limitBytes)
        assertEquals("PHOTO_NOT_FOUND", (repository.getPhoto("x") as LibraryResult.Failure).error.code)
    }

    @Test
    fun `unknown enum value is reported instead of crashing`() = runTest {
        val body = example("libraryGetPhoto.success").getJSONObject("body").put("ocrStatus", "SOMETHING_NEW")
        server.enqueue(MockResponse().setResponseCode(200).setBody(body.toString()))
        val result = repository.getPhoto("33333333-3333-4333-8333-333333333333") as LibraryResult.Failure
        assertEquals("BAD_RESPONSE", result.error.code)
    }

    @Test
    fun `network failure is retryable`() = runTest {
        server.shutdown()
        val failure = repository.quota() as LibraryResult.Failure
        assertEquals("NETWORK_ERROR", failure.error.code)
        assertTrue(failure.error.retryable)
    }

    @Test
    fun `selected file keeps local key out of request`() = runTest {
        val created = UploadSession.create(listOf(SelectedFile("content://secret/1", "a.jpg", 5)))
        respond("libraryReserveUpload.success")
        repository.reserve(created)
        val body = server.takeRequest().body.readUtf8()
        assertFalse(body.contains("content://"))
        assertFalse(body.contains("sourceKey"))
        assertTrue(body.contains(created.entries.single().itemId))
    }

    @Test
    fun `missing image and revoked permission are not network retries`() = runTest {
        for (error in listOf(FileNotFoundException("gone"), SecurityException("revoked"))) {
            val failure = repository.uploadItem(session, session.entries[0], "image/jpeg", UploadSource { throw error }) as LibraryResult.Failure
            assertEquals("SOURCE_UNAVAILABLE", failure.error.code)
            assertFalse(failure.error.retryable)
        }
    }

    @Test
    fun `source read failure is not a network retry`() = runTest {
        val failure = repository.uploadItem(session, session.entries[0], "image/jpeg", UploadSource {
            object : InputStream() { override fun read(): Int = throw IOException("source disconnected") }
        }) as LibraryResult.Failure
        assertEquals("SOURCE_UNAVAILABLE", failure.error.code)
        assertFalse(failure.error.retryable)
    }

    @Test
    fun `old repository cannot send with a new session`() = runTest {
        var scope = UUID.randomUUID()
        val bound = ApiLibraryRepository(OkHttpClient(), server.url("/v1/")) { scope }
        scope = UUID.randomUUID()
        val failure = bound.quota() as LibraryResult.Failure
        assertEquals("SESSION_CHANGED", failure.error.code)
        assertFalse(failure.error.retryable)
        assertEquals(0, server.requestCount)
    }

    @Test
    fun `session switch during transport failure is not reported as network error`() = runTest {
        var scope = UUID.randomUUID()
        val client = OkHttpClient.Builder().addInterceptor {
            scope = UUID.randomUUID()
            throw IOException("session changed")
        }.build()
        val bound = ApiLibraryRepository(client, server.url("/v1/")) { scope }
        val failure = bound.quota() as LibraryResult.Failure
        assertEquals("SESSION_CHANGED", failure.error.code)
        assertFalse(failure.error.retryable)
    }
}
