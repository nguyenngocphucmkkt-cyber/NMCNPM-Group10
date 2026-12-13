package vn.group10.photos.core

import android.content.Context
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import coil.ImageLoader
import coil.compose.AsyncImage
import coil.request.ImageRequest
import coil.request.CachePolicy
import vn.group10.photos.feature.library.data.ApiLibraryRepository
import vn.group10.photos.feature.library.model.LibraryResult
import java.time.OffsetDateTime
import java.time.ZoneId
import java.time.format.DateTimeFormatter

private object AppImages {
    private var loader: ImageLoader? = null
    @Synchronized fun get(context: Context): ImageLoader = loader ?: ImageLoader.Builder(context.applicationContext)
        .okHttpClient(Network.client).diskCache(null).build().also { loader = it }
}

@Composable
fun SignedPhoto(photoId: String, modifier: Modifier = Modifier, variant: String = "thumbnail", onClick: (() -> Unit)? = null,
    naturalAspect: Boolean = false, description: String = "Ảnh", onName: ((String) -> Unit)? = null) {
    val session by Network.session.collectAsState()
    val scope = session?.scope
    val context = LocalContext.current
    var url by remember(scope, photoId, variant) { mutableStateOf<String?>(null) }
    var attempt by remember(scope, photoId, variant) { mutableIntStateOf(0) }
    var error by remember(scope, photoId, variant) { mutableStateOf("") }
    var ratio by remember(scope, photoId, variant) { mutableFloatStateOf(1f) }
    var loaded by remember(scope, photoId, variant, attempt) { mutableStateOf(false) }
    val repo = remember(scope) { ApiLibraryRepository(Network.client, Network.baseUrl) }
    LaunchedEffect(scope, photoId, variant, attempt) {
        url = null; error = ""
        when (val result = repo.photoUrl(photoId, variant)) {
            is LibraryResult.Ok -> {
                url = result.value.url
                onName?.invoke(result.value.name)
            }
            is LibraryResult.Failure -> error = result.error.message
        }
    }
    Box(modifier.then(if (naturalAspect) Modifier.aspectRatio(ratio) else Modifier.background(MaterialTheme.colorScheme.surfaceVariant))
        .then(if (onClick != null) Modifier.clickable(onClick = onClick) else Modifier), contentAlignment = Alignment.Center) {
        if (url != null && error.isEmpty()) AsyncImage(
            model = ImageRequest.Builder(context).data(url).memoryCacheKey("$scope:$photoId:$variant:$attempt")
                .diskCachePolicy(CachePolicy.DISABLED).crossfade(150).build(),
            imageLoader = AppImages.get(context), contentDescription = description, contentScale = if (variant == "original") ContentScale.Fit else ContentScale.Crop,
            modifier = Modifier.fillMaxSize().then(if (loaded) Modifier.testTag("loaded-photo") else Modifier),
            onSuccess = { result ->
                loaded = true
                val size = result.painter.intrinsicSize
                if (size.width.isFinite() && size.height.isFinite() && size.width > 0 && size.height > 0) ratio = size.width / size.height
            },
            onError = { if (attempt == 0) attempt++ else error = "Chưa tải được ảnh." },
        )
        else if (error.isNotEmpty()) Column(horizontalAlignment = Alignment.CenterHorizontally) {
            Text("Chưa tải được ảnh", style = MaterialTheme.typography.labelSmall)
            TextButton(onClick = { attempt++ }) { Text("Thử lại") }
        } else CircularProgressIndicator(Modifier.size(24.dp))
    }
}

fun displayDate(value: String?): String = if (value.isNullOrBlank()) "Chưa có thông tin" else runCatching {
    OffsetDateTime.parse(value).atZoneSameInstant(ZoneId.of("Asia/Ho_Chi_Minh"))
        .format(DateTimeFormatter.ofPattern("dd/MM/yyyy HH:mm"))
}.getOrDefault("Chưa có thông tin")
