package vn.group10.photos.core

import org.junit.Assert.*
import org.junit.Test

class SessionStorageTest {
    @Test fun restoresPersistsRotationAndIgnoresStaleSessionLogout() {
        val old = Session("a", "access", refreshToken = "old")
        val store = object : SessionStorage {
            var saved: Session? = old
            override fun read() = saved
            override fun write(session: Session?) { saved = session }
        }
        val state = SessionState().apply { initialize(store) }
        assertEquals(old, state.value)
        state.replace(old.scope, old.copy(refreshToken = "rotated"))
        assertEquals("rotated", store.saved?.refreshToken)
        state.update(Session("b", "new", refreshToken = "other"))
        state.replace(old.scope, null)
        assertEquals("b", store.saved?.owner)
        state.update(null)
        assertNull(SessionState().apply { initialize(store) }.value)
    }
}
