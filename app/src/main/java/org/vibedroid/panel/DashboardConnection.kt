package org.vibedroid.panel

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.*
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL

private fun JSONObject.string(key: String) = optString(key, "").takeUnless { it == "null" }.orEmpty()
private fun JSONObject.objects(key: String): List<JSONObject> {
    val array = optJSONArray(key) ?: return emptyList()
    return (0 until array.length()).mapNotNull { array.optJSONObject(it) }
}
data class Model(val id: String, val name: String)
data class Turn(val prompt: String, val response: String, val status: String, val error: String)
data class Event(val time: String, val label: String, val detail: String)
data class Quota(val group: String, val window: String, val remaining: Double?, val reset: String)
data class PanelState(
    val connection: String, val model: String, val session: String, val running: Boolean,
    val models: List<Model>, val turns: List<Turn>, val events: List<Event>, val quotas: List<Quota>
) {
    companion object {
        fun parse(json: JSONObject) = PanelState(
            json.string("connection"), json.string("model"), json.string("sessionId"),
            json.optBoolean("running"),
            json.objects("modelOptions").map { Model(it.string("modelId"), it.string("name")) },
            json.objects("turns").map { Turn(it.string("prompt"), it.string("response"), it.string("status"), it.string("error")) },
            json.objects("events").map { Event(it.string("time"), it.string("label"), it.string("detail")) },
            json.objects("quotas").map {
                Quota(it.string("group"), it.string("window"), it.optDouble("remaining").takeIf { n -> n.isFinite() && n in 0.0..1.0 }, it.string("reset"))
            }
        )
    }
}

class DashboardApi(private val port: Int, private val token: String) {
    suspend fun request(path: String, payload: JSONObject? = null): JSONObject = withContext(Dispatchers.IO) {
        val connection = URL("http://127.0.0.1:$port$path").openConnection() as HttpURLConnection
        try {
            connection.instanceFollowRedirects = false
            connection.connectTimeout = 4000
            connection.readTimeout = 5000
            connection.setRequestProperty("Accept", "application/json")
            connection.setRequestProperty("X-Local-Token", token)
            if (payload != null) {
                connection.requestMethod = "POST"
                connection.doOutput = true
                connection.setRequestProperty("Content-Type", "application/json; charset=utf-8")
                connection.outputStream.use { it.write(payload.toString().toByteArray(Charsets.UTF_8)) }
            }
            if (connection.responseCode !in 200..299) error("Servidor retornou HTTP ${connection.responseCode}")
            val body = connection.inputStream.use { input ->
                val output = java.io.ByteArrayOutputStream()
                val buffer = ByteArray(8192)
                while (true) {
                    val count = input.read(buffer)
                    if (count < 0) break
                    require(output.size() + count <= 4_000_000) { "Resposta muito grande" }
                    output.write(buffer, 0, count)
                }
                output.toString("UTF-8")
            }
            JSONObject(body)
        } finally { connection.disconnect() }
    }
}

class DashboardViewModel : ViewModel() {
    var state by mutableStateOf<PanelState?>(null)
        private set
    var connected by mutableStateOf(false)
        private set
    var status by mutableStateOf("Desconectado")
        private set
    var submitting by mutableStateOf(false)
        private set
    private var api: DashboardApi? = null
    private var poll: Job? = null
    private var generation = 0
    fun connect(port: String, token: String) {
        val number = port.toIntOrNull()
        if (number == null || number !in 1024..65535 || token.isBlank()) {
            status = "Informe porta válida e token de acesso."
            return
        }
        disconnect()
        val client = DashboardApi(number, token.trim())
        api = client
        val current = generation
        poll = viewModelScope.launch {
            while (isActive && current == generation) {
                try {
                    val result = PanelState.parse(client.request("/api/state"))
                    if (current != generation) return@launch
                    state = result
                    connected = true
                    status = "Painel atualizado"
                } catch (e: CancellationException) { throw e }
                catch (_: Exception) {
                    connected = false
                    status = "Conexão indisponível. Tentando novamente..."
                }
                delay(1500)
            }
        }
    }
    fun disconnect() {
        generation++
        poll?.cancel()
        api = null
        state = null
        connected = false
        submitting = false
        status = "Desconectado"
    }
    fun send(prompt: String, fresh: Boolean, accepted: () -> Unit) {
        if (prompt.isBlank() || prompt.length > 20000) return
        submit("/api/send", JSONObject().put("prompt", prompt.trim()).put("newSession", fresh), accepted)
    }
    fun changeModel(id: String) = submit("/api/model", JSONObject().put("modelId", id)) {}
    private fun submit(path: String, payload: JSONObject, accepted: () -> Unit) {
        val client = api ?: return
        if (!connected || submitting || state?.running == true) return
        submitting = true
        val current = generation
        viewModelScope.launch {
            try {
                client.request(path, payload)
                if (current == generation) accepted()
                val latest = PanelState.parse(client.request("/api/state"))
                if (current == generation) {
                    state = latest
                }
            } catch (e: CancellationException) { throw e }
            catch (_: Exception) {
                if (current == generation) status = "Não foi possível confirmar a operação. Confira o histórico."
            } finally { if (current == generation) submitting = false }
        }
    }
}


