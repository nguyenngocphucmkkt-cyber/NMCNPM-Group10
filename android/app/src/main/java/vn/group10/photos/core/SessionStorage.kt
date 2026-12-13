package vn.group10.photos.core

import android.app.Application
import android.content.Context
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Base64
import org.json.JSONObject
import java.security.GeneralSecurityException
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

interface SessionStorage {
    fun read(): Session?
    fun write(session: Session?)
}

class PhotoApplication : Application() {
    override fun onCreate() {
        super.onCreate()
        Network.sessions.initialize(DeviceSessionStorage(this, Network.baseUrl.toString()))
    }
}

internal class DeviceSessionStorage(context: Context, private val origin: String) : SessionStorage {
    private val prefs = context.getSharedPreferences("account_session", Context.MODE_PRIVATE)
    private val alias = "photo-session-v1"
    private fun key(create: Boolean): SecretKey? {
        val keys = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
        (keys.getKey(alias, null) as? SecretKey)?.let { return it }
        if (!create) return null
        return KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore").apply {
            init(KeyGenParameterSpec.Builder(alias, KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
                .setBlockModes(KeyProperties.BLOCK_MODE_GCM).setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE).build())
        }.generateKey()
    }

    override fun read(): Session? {
        val data = prefs.getString("session", null) ?: return null
        return try {
            val parts = data.split('.', limit = 2)
            require(parts.size == 2)
            val secret = key(false) ?: throw GeneralSecurityException("Missing session key")
            val cipher = Cipher.getInstance("AES/GCM/NoPadding")
            cipher.init(Cipher.DECRYPT_MODE, secret, GCMParameterSpec(128, Base64.decode(parts[0], Base64.NO_WRAP)))
            cipher.updateAAD(origin.toByteArray(Charsets.UTF_8))
            val json = JSONObject(String(cipher.doFinal(Base64.decode(parts[1], Base64.NO_WRAP)), Charsets.UTF_8))
            Session(json.getString("owner"), json.getString("access"), refreshToken = json.getString("refresh"),
                displayName = json.optString("name"), email = json.optString("email"))
        } catch (e: Exception) {
            prefs.edit().remove("session").commit()
            null
        }
    }

    override fun write(session: Session?) {
        if (session == null) {
            prefs.edit().remove("session").commit()
            return
        }
        val data = JSONObject().put("owner", session.owner).put("access", session.accessToken)
            .put("refresh", session.refreshToken).put("name", session.displayName).put("email", session.email)
        try {
            val cipher = Cipher.getInstance("AES/GCM/NoPadding")
            cipher.init(Cipher.ENCRYPT_MODE, key(true))
            cipher.updateAAD(origin.toByteArray(Charsets.UTF_8))
            val sealed = cipher.doFinal(data.toString().toByteArray(Charsets.UTF_8))
            val blob = Base64.encodeToString(cipher.iv, Base64.NO_WRAP) + "." + Base64.encodeToString(sealed, Base64.NO_WRAP)
            prefs.edit().putString("session", blob).commit()
        } catch (e: GeneralSecurityException) {
            // A rotated token must never fall back to a stale persisted session.
            prefs.edit().remove("session").commit()
        }
    }
}
