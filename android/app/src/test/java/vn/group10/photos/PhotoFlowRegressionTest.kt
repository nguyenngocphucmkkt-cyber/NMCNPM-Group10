package vn.group10.photos

import org.junit.Rule
import org.junit.Test
import org.junit.Assert.*
import okhttp3.RequestBody
import okhttp3.ResponseBody
import okhttp3.ResponseBody.Companion.toResponseBody
import retrofit2.Response
import vn.group10.photos.core.SessionScope
import vn.group10.photos.feature.library.domain.UploadCoordinator
import vn.group10.photos.feature.library.model.*
import vn.group10.photos.feature.search.*

class PhotoFlowRegressionTest {
    @get:Rule val main = MainDispatcherRule()
    @Test fun historyResultRestoresSavedCriteria() {
        val api = object : SearchApi {
            override suspend fun search(token:String,input:RequestBody,scope:SessionScope?):Response<ResponseBody> = error("unused")
            override suspend fun delete(token:String,id:String,scope:SessionScope?) = Response.success("{}".toResponseBody())
            override suspend fun history(token:String,scope:SessionScope?) = Response.success("""[{"searchId":"old","criteria":{"contentText":"rừng"}}]""".toResponseBody())
            override suspend fun page(token:String,id:String,offset:Int,scope:SessionScope?) = Response.success("""{"searchId":"old","nextOffset":null,"total":1,"status":"COMPLETE","items":[{"photoId":"forest","position":1,"available":true}]}""".toResponseBody())
        }
        val vm=SearchViewModel()
        val repo=SearchRepository("test",api)
        vm.edit(Conditions(description="biển"))
        vm.showHistory(repo)
        vm.open(repo,vm.history!!.single().id)
        assertEquals("forest",vm.page!!.hits.single().id)
        assertEquals("rừng", vm.fields.description)
    }
    @Test fun invalidImageDoesNotOfferRetryForTheSameBytes() {
        val row=UploadRow("1","photo.jpg",100,UploadItemStatus.FAILED,error=ApiError("INVALID_IMAGE","Ảnh hỏng",false))
        val session=UploadSession("batch",listOf(UploadSession.Entry("1","local","photo.jpg",100)))
        assertFalse(UploadCoordinator.State(session=session,rows=listOf(row)).canRetry)
    }
}
