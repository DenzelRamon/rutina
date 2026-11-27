package mx.edu.unidad4.rutina

import android.content.Context
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import java.time.LocalDate

/** Modelo de un hábito. `doneDays` guarda las fechas ISO en que se completó. */
data class Habit(val id: Long, val name: String, val emoji: String, val doneDays: Set<String> = emptySet()) {
    fun isDoneToday() = LocalDate.now().toString() in doneDays
    fun streak(): Int {
        var d = LocalDate.now()
        if (d.toString() !in doneDays) d = d.minusDays(1)
        var n = 0
        while (d.toString() in doneDays) { n++; d = d.minusDays(1) }
        return n
    }
}

/** Persistencia local mínima con SharedPreferences (sin red, sin datos personales). */
class HabitStore(ctx: Context) {
    private val prefs = ctx.getSharedPreferences("habits", Context.MODE_PRIVATE)
    fun load(): List<Habit> = prefs.getStringSet("list", null)?.mapNotNull { row ->
        val p = row.split("|")
        if (p.size < 3) null
        else Habit(p[0].toLong(), p[1], p[2], p.getOrNull(3)?.split(",")?.filter { it.isNotBlank() }?.toSet() ?: emptySet())
    }?.sortedBy { it.id } ?: defaults()
    fun save(list: List<Habit>) = prefs.edit().putStringSet("list",
        list.map { "${it.id}|${it.name.replace("|", " ")}|${it.emoji}|${it.doneDays.joinToString(",")}" }.toSet()).apply()
    private fun defaults() = listOf(
        Habit(1, "Beber 2 L de agua", "💧"), Habit(2, "Leer 20 minutos", "📖"),
        Habit(3, "Caminar 30 minutos", "🚶"), Habit(4, "Meditar", "🧘"))
}

private val Green = Color(0xFF1F6F5C)
private val Sand = Color(0xFFF4EBD9)
private val Amber = Color(0xFFF2B84B)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        val store = HabitStore(this)
        setContent {
            MaterialTheme(colorScheme = lightColorScheme(primary = Green, secondary = Amber, background = Sand, surface = Color.White)) {
                RutinaApp(store)
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun RutinaApp(store: HabitStore) {
    var habits by remember { mutableStateOf(store.load()) }
    var tab by rememberSaveable { mutableIntStateOf(0) }
    var showAdd by remember { mutableStateOf(false) }
    fun update(list: List<Habit>) { habits = list; store.save(list) }

    Scaffold(
        topBar = { TopAppBar(title = { Text(if (tab == 0) "Hoy" else "Progreso", fontWeight = FontWeight.Bold) }) },
        floatingActionButton = {
            if (tab == 0) FloatingActionButton(onClick = { showAdd = true }, containerColor = Amber) {
                Icon(Icons.Default.Add, contentDescription = "Agregar hábito")
            }
        },
        bottomBar = {
            NavigationBar {
                NavigationBarItem(selected = tab == 0, onClick = { tab = 0 },
                    icon = { Icon(Icons.Default.CheckCircle, null) }, label = { Text("Hoy") })
                NavigationBarItem(selected = tab == 1, onClick = { tab = 1 },
                    icon = { Icon(Icons.Default.BarChart, null) }, label = { Text("Progreso") })
            }
        },
        containerColor = Sand
    ) { pad ->
        Box(Modifier.padding(pad)) {
            if (tab == 0) TodayScreen(habits,
                onToggle = { h ->
                    val today = LocalDate.now().toString()
                    update(habits.map {
                        if (it.id != h.id) it
                        else it.copy(doneDays = if (it.isDoneToday()) it.doneDays - today else it.doneDays + today)
                    })
                },
                onDelete = { h -> update(habits.filter { it.id != h.id }) })
            else ProgressScreen(habits)
        }
    }

    if (showAdd) AddHabitDialog(
        onDismiss = { showAdd = false },
        onAdd = { name, emoji ->
            update(habits + Habit((habits.maxOfOrNull { it.id } ?: 0) + 1, name, emoji))
            showAdd = false
        })
}

@Composable
fun TodayScreen(habits: List<Habit>, onToggle: (Habit) -> Unit, onDelete: (Habit) -> Unit) {
    val done = habits.count { it.isDoneToday() }
    LazyColumn(contentPadding = PaddingValues(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        item {
            Card(colors = CardDefaults.cardColors(containerColor = Green)) {
                Column(Modifier.padding(20.dp)) {
                    Text("$done de ${habits.size} completados", color = Color.White, style = MaterialTheme.typography.titleLarge)
                    Spacer(Modifier.height(12.dp))
                    LinearProgressIndicator(
                        progress = { if (habits.isEmpty()) 0f else done / habits.size.toFloat() },
                        modifier = Modifier.fillMaxWidth().height(8.dp), color = Amber, trackColor = Color.White.copy(alpha = .25f))
                }
            }
        }
        items(habits, key = { it.id }) { h ->
            Card(onClick = { onToggle(h) }, colors = CardDefaults.cardColors(containerColor = Color.White)) {
                Row(Modifier.padding(16.dp), verticalAlignment = Alignment.CenterVertically) {
                    Text(h.emoji, style = MaterialTheme.typography.headlineSmall)
                    Spacer(Modifier.width(16.dp))
                    Column(Modifier.weight(1f)) {
                        Text(h.name, style = MaterialTheme.typography.titleMedium)
                        Text("Racha: ${h.streak()} días", style = MaterialTheme.typography.bodySmall, color = Color.Gray)
                    }
                    IconButton(onClick = { onDelete(h) }) { Icon(Icons.Default.DeleteOutline, "Eliminar", tint = Color.Gray) }
                    Checkbox(checked = h.isDoneToday(), onCheckedChange = { onToggle(h) })
                }
            }
        }
    }
}

@Composable
fun ProgressScreen(habits: List<Habit>) {
    val days = (6 downTo 0).map { LocalDate.now().minusDays(it.toLong()) }
    LazyColumn(contentPadding = PaddingValues(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        item { Text("Últimos 7 días", style = MaterialTheme.typography.titleMedium) }
        items(habits, key = { it.id }) { h ->
            Card(colors = CardDefaults.cardColors(containerColor = Color.White)) {
                Column(Modifier.padding(16.dp)) {
                    Text("${h.emoji}  ${h.name}", style = MaterialTheme.typography.titleMedium)
                    Spacer(Modifier.height(8.dp))
                    Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                        days.forEach { d ->
                            val ok = d.toString() in h.doneDays
                            Surface(shape = MaterialTheme.shapes.small, color = if (ok) Green else Sand,
                                modifier = Modifier.size(32.dp)) {
                                Box(contentAlignment = Alignment.Center) {
                                    Text(d.dayOfMonth.toString(), color = if (ok) Color.White else Color.Gray,
                                        style = MaterialTheme.typography.labelSmall)
                                }
                            }
                        }
                    }
                    Spacer(Modifier.height(8.dp))
                    Text("Mejor racha actual: ${h.streak()} días", style = MaterialTheme.typography.bodySmall)
                }
            }
        }
    }
}

@Composable
fun AddHabitDialog(onDismiss: () -> Unit, onAdd: (String, String) -> Unit) {
    var name by remember { mutableStateOf("") }
    val emojis = listOf("💧", "📖", "🚶", "🧘", "🍎", "😴", "💪", "✍️")
    var emoji by remember { mutableStateOf(emojis.first()) }
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Nuevo hábito") },
        text = {
            Column {
                OutlinedTextField(value = name, onValueChange = { name = it.take(40) }, label = { Text("Nombre") }, singleLine = true)
                Spacer(Modifier.height(12.dp))
                Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                    emojis.forEach { e ->
                        FilterChip(selected = e == emoji, onClick = { emoji = e }, label = { Text(e) })
                    }
                }
            }
        },
        confirmButton = { TextButton(enabled = name.isNotBlank(), onClick = { onAdd(name.trim(), emoji) }) { Text("Agregar") } },
        dismissButton = { TextButton(onClick = onDismiss) { Text("Cancelar") } }
    )
}
