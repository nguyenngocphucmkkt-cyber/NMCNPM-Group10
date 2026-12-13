package vn.group10.photos.feature.auth

import android.content.Context
import androidx.credentials.CredentialManager
import androidx.credentials.CustomCredential
import androidx.credentials.GetCredentialRequest
import androidx.credentials.exceptions.GetCredentialCancellationException
import androidx.credentials.exceptions.GetCredentialException
import com.google.android.libraries.identity.googleid.GetSignInWithGoogleOption
import com.google.android.libraries.identity.googleid.GoogleIdTokenCredential
import vn.group10.photos.BuildConfig

/** Only invoked from the Google button. ID tokens stay in memory until the backend exchange finishes. */
suspend fun requestGoogleIdToken(context: Context): String? {
    check(BuildConfig.GOOGLE_WEB_CLIENT_ID.isNotBlank()) { "Chưa cấu hình Google Web client ID cho ứng dụng." }
    val option = GetSignInWithGoogleOption.Builder(BuildConfig.GOOGLE_WEB_CLIENT_ID).build()
    val request = GetCredentialRequest.Builder().addCredentialOption(option).build()
    try {
        val credential = CredentialManager.create(context).getCredential(context, request).credential
        check(credential is CustomCredential && credential.type == GoogleIdTokenCredential.TYPE_GOOGLE_ID_TOKEN_CREDENTIAL) {
            "Google chưa trả thông tin đăng nhập hợp lệ."
        }
        return GoogleIdTokenCredential.createFrom(credential.data).idToken
    } catch (_: GetCredentialCancellationException) {
        return null
    } catch (_: GetCredentialException) {
        throw IllegalStateException("Chưa đăng nhập được Google. Hãy kiểm tra mạng và tài khoản Google trên thiết bị.")
    }
}
