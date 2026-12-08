package vn.group10.photos.feature.albums

import kotlinx.coroutines.runBlocking
import okhttp3.OkHttpClient
import okhttp3.mockwebserver.*
import org.junit.After
import org.junit.Assert.*
import org.junit.Test
import vn.group10.photos.core.*
import vn.group10.photos.example

class AlbumsRepositoryTest {
    private val server = MockWebServer().apply { start() }
    private val repo = AlbumsRepository(ApiTransport(OkHttpClient(), server.url("/v1/"), null))
    @After fun close() { server.shutdown() }
    private fun respond(name: String, code: Int = 200) { server.enqueue(MockResponse().setResponseCode(code).setBody(example("albums/$name"))) }

    @Test fun pagesAndDetailFollowContract() = runBlocking {
        respond("listAlbums.success"); respond("getAlbum.success")
        val list = repo.list(2)
        assertEquals("/v1/albums?page=2", server.takeRequest().path)
        assertEquals(1, list.items.single().count)
        val detail = repo.detail(list.items.single().id, 2)
        assertEquals("/v1/albums/${detail.id}?page=2", server.takeRequest().path)
        assertEquals(1, detail.photos.size)
    }
    @Test fun lostCreateResponseIsResentWithIdenticalBody() = runBlocking {
        val action = AlbumsRepository.create("Biển Đà Nẵng", listOf("00000000-0000-4000-8000-000000000002"))
        respond("createAlbum.success", 201); respond("createAlbum.success", 201)
        val first = repo.execute(action); val second = repo.execute(action)
        assertEquals(first?.id, second?.id)
        assertEquals(server.takeRequest().body.readUtf8(), server.takeRequest().body.readUtf8())
    }
    @Test fun renameAddRemoveAndDeleteUseContractMethodsAndBodies() = runBlocking {
        val id = "00000000-0000-4000-8000-000000000005"
        val photo = "00000000-0000-4000-8000-000000000002"
        val cases = listOf(
            AlbumsRepository.rename(id, "Biển mùa hè") to "renameAlbum.success",
            AlbumsRepository.photos(id, listOf(photo), false) to "addAlbumPhotos.success",
            AlbumsRepository.photos(id, listOf(photo), true) to "removeAlbumPhotos.success",
            AlbumsRepository.delete(id) to "deleteAlbum.success")
        for ((action, fixture) in cases) {
            respond(fixture); repo.execute(action)
            val request = server.takeRequest()
            assertEquals("/v1/${action.path}", request.path); assertEquals(action.method, request.method)
            assertEquals(action.body, request.body.readUtf8())
        }
    }
    @Test fun duplicateNameAndUnavailablePhotosRemainBusinessErrors() = runBlocking {
        for ((fixture, status) in listOf("createAlbum.error" to 409, "addAlbumPhotos.error" to 404)) {
            respond(fixture, status)
            val expected = vn.group10.photos.exampleJson("albums/$fixture")
            try { repo.execute(AlbumsRepository.create("Biển", emptyList())); fail("Expected error") }
            catch (e: ApiException) { assertEquals(expected.getString("code"), e.code); assertTrue(e.userMessage().isNotBlank()) }
        }
    }
}
