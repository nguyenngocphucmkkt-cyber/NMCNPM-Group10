package vn.group10.photos.feature.search

import org.junit.Assert.*
import org.junit.Test
import vn.group10.photos.core.Network
import vn.group10.photos.core.Session

class SearchStateTest {
    @Test fun aTimeModeAloneIsNotAQuery() {
        assertFalse(Conditions(captured=true, ocr=" ").ready())
        assertTrue(Conditions(province="48").ready())
    }
    @Test fun newSearchAndConsentHaveIndependentRequestIds() {
        val fields=Conditions(ocr="Đà Nẵng")
        assertNotEquals(SearchAttempt(fields).id,SearchAttempt(fields,true).id)
    }
    @Test fun tokenRefreshKeepsScopeAndReloginStartsFresh() {
        Network.update(Session("A","first"))
        val first=Network.session.value!!.scope
        Network.update(Session("A","refresh"))
        assertEquals(first,Network.session.value!!.scope)
        Network.update(null)
        Network.update(Session("A","new session"))
        assertNotEquals(first,Network.session.value!!.scope)
        Network.update(null)
    }
}
