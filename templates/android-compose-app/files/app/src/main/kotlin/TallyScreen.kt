package {{applicationId}}

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.material3.Button
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp
import {{applicationId}}.domain.Tally

/** The tally's label and the buttons that change it; the count survives rotation. */
@Composable
fun TallyScreen(modifier: Modifier = Modifier) {
    var value by rememberSaveable { mutableStateOf(0) }
    val tally = Tally(value)
    Surface(modifier.fillMaxSize()) {
        Column(
            modifier = Modifier.safeDrawingPadding(),
            verticalArrangement = Arrangement.spacedBy(16.dp, Alignment.CenterVertically),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Text(tally.label, style = MaterialTheme.typography.headlineMedium)
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedButton(onClick = { value = tally.decrement().value }, enabled = value > 0) { Text("Decrease") }
                Button(onClick = { value = tally.increment().value }) { Text("Increase") }
                OutlinedButton(onClick = { value = tally.reset().value }) { Text("Reset") }
            }
        }
    }
}

@Preview(showBackground = true)
@Composable
private fun TallyScreenPreview() {
    MaterialTheme { TallyScreen() }
}
