package vn.group10.photos.feature.search

import org.junit.Assert.*
import org.junit.Test
import vn.group10.photos.core.Province

class SearchPresentationTest {
    @Test fun selectedDatesStayIsoInRequestsAndBecomeReadableInHistory() {
        val fields = Conditions(from = "2026-12-08", to = "2026-12-10", captured = true)
        assertEquals("2026-12-08", fields.json().getString("dateFrom"))
        val label = historyLabel(HistoryItem("search", "", fields), emptyList())
        assertTrue(label.contains("08/12/2026")); assertTrue(label.contains("10/12/2026"))
        assertTrue(label.contains("Ngày chụp")); assertFalse(label.contains("2026-12-08"))
    }

    @Test fun provinceNamesDoNotReplaceNumericOcrQueries() {
        val fields = Conditions(ocr = "48", province = "01")
        val label = historyLabel(HistoryItem("search", "", fields), listOf(Province("01", "Hà Nội"), Province("48", "Đà Nẵng")))
        assertTrue(label.contains("Chữ: 48")); assertTrue(label.contains("Hà Nội"))
        assertFalse(label.contains("Đà Nẵng"))
    }
}
