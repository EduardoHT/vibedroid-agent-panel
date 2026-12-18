package org.vibedroid.panel

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.lifecycle.viewmodel.compose.viewModel

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.setFlags(android.view.WindowManager.LayoutParams.FLAG_SECURE, android.view.WindowManager.LayoutParams.FLAG_SECURE)
        setContent {
            MaterialTheme(colorScheme = darkColorScheme(
                primary = Color(0xFFA7E7C2), background = Color(0xFF10131B),
                surface = Color(0xFF1B202B), secondary = Color(0xFFB3C5F7)
            )) { Dashboard() }
        }
    }
}

@Composable
fun Dashboard(vm: DashboardViewModel = viewModel()) {
    var port by remember { mutableStateOf("4401") }
    var token by remember { mutableStateOf("") }
    var prompt by remember { mutableStateOf("") }
    var fresh by remember { mutableStateOf(false) }
    var tab by remember { mutableIntStateOf(0) }
    var showModels by remember { mutableStateOf(false) }
    val state = vm.state
    val available = vm.connected && !vm.submitting && state?.running == false
    Scaffold { inset ->
        Column(Modifier.fillMaxSize().padding(inset).padding(horizontal = 20.dp)) {
            Spacer(Modifier.height(20.dp))
            Text("VibeDroid", style = MaterialTheme.typography.headlineLarge)
            Text("Painel de agentes", color = MaterialTheme.colorScheme.secondary)
            Spacer(Modifier.height(12.dp))
            Text(vm.status, color = MaterialTheme.colorScheme.primary)
            if (state == null) {
                Spacer(Modifier.height(16.dp))
                Text("Conecte o painel local por USB e informe o token fornecido pelo servidor.")
                OutlinedTextField(port, { port = it }, label = { Text("Porta local") }, singleLine = true,
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number), modifier = Modifier.fillMaxWidth())
                OutlinedTextField(token, { token = it }, label = { Text("Token de acesso") }, singleLine = true,
                    visualTransformation = PasswordVisualTransformation(), modifier = Modifier.fillMaxWidth())
                Button(onClick = { vm.connect(port, token); token = "" }, modifier = Modifier.fillMaxWidth()) { Text("Conectar") }
                TextButton(onClick = { vm.disconnect() }) { Text("Cancelar conexão") }
                return@Scaffold
            }
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                Text(state.connection.ifBlank { "Estado desconhecido" })
                TextButton(onClick = { vm.disconnect(); prompt = "" }) { Text("Desconectar") }
            }
            TextButton(onClick = { showModels = true }, enabled = available && state.models.isNotEmpty()) {
                Text(state.model.ifBlank { "Selecionar modelo" })
            }
            DropdownMenu(expanded = showModels, onDismissRequest = { showModels = false }) {
                state.models.forEach { model ->
                    DropdownMenuItem(text = { Text(model.name) }, onClick = { showModels = false; vm.changeModel(model.id) })
                }
            }
            Text(if (state.session.isBlank()) "Sem sessão" else "Sessão ativa • " + state.session.take(8), style = MaterialTheme.typography.labelMedium)
            TabRow(selectedTabIndex = tab) {
                listOf("Conversa", "Eventos", "Franquias").forEachIndexed { index, title ->
                    Tab(selected = tab == index, onClick = { tab = index }, text = { Text(title) })
                }
            }
            if (state.running || vm.submitting) LinearProgressIndicator(Modifier.fillMaxWidth())
            LazyColumn(Modifier.weight(1f).fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(10.dp), contentPadding = PaddingValues(vertical = 14.dp)) {
                when (tab) {
                    0 -> {
                        if (state.turns.isEmpty()) item { Text("Envie uma mensagem para iniciar a conversa.") }
                        items(state.turns) { turn ->
                            InfoCard("Você", turn.prompt)
                            Spacer(Modifier.height(8.dp))
                            InfoCard("Agente • ${turn.status}", turn.response.ifBlank { turn.error.ifBlank { "Aguardando resposta" } })
                        }
                    }
                    1 -> {
                        if (state.events.isEmpty()) item { Text("Nenhum evento disponível.") }
                        items(state.events.asReversed()) { event -> InfoCard(event.label, event.time + "\n" + event.detail) }
                    }
                    2 -> {
                        if (state.quotas.isEmpty()) item { Text("Franquias indisponíveis no servidor.") }
                        items(state.quotas) { quota ->
                            Card(Modifier.fillMaxWidth()) {
                                Column(Modifier.padding(14.dp)) {
                                    Text(quota.group, style = MaterialTheme.typography.titleMedium)
                                    Text(quota.window)
                                    quota.remaining?.let {
                                        LinearProgressIndicator(progress = { it.toFloat() }, modifier = Modifier.fillMaxWidth().padding(vertical = 8.dp))
                                        Text("${(it * 100).toInt()}% disponível")
                                    } ?: Text("Saldo indisponível")
                                    if (quota.reset.isNotBlank()) Text("Renovação: ${quota.reset}")
                                }
                            }
                        }
                    }
                }
            }
            if (tab == 0) {
                Row { Checkbox(checked = fresh, onCheckedChange = { fresh = it }, enabled = available); Text("Nova sessão", modifier = Modifier.padding(top = 14.dp)) }
                OutlinedTextField(prompt, { prompt = it }, label = { Text("Mensagem") }, modifier = Modifier.fillMaxWidth(), maxLines = 5)
                Button(onClick = { vm.send(prompt, fresh) { prompt = ""; fresh = false } }, enabled = available && prompt.isNotBlank() && prompt.length <= 20000, modifier = Modifier.fillMaxWidth()) { Text("Enviar") }
            }
            Spacer(Modifier.height(12.dp))
        }
    }
}
@Composable
fun InfoCard(title: String, detail: String) {
    Card(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(14.dp)) {
            Text(title, style = MaterialTheme.typography.titleMedium, color = MaterialTheme.colorScheme.primary)
            Spacer(Modifier.height(5.dp))
            Text(detail)
        }
    }
}


