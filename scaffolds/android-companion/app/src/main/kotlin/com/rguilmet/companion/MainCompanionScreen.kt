package com.rguilmet.companion

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.rguilmet.fic.ble.FicControlMode
import com.rguilmet.fic.ble.FicInstrumentSnapshot

@Composable
fun MainCompanionScreen(
    snapshot: FicInstrumentSnapshot,
    onRequestSnapshot: () -> Unit,
    onSetControlMode: (FicControlMode) -> Unit,
    modifier: Modifier = Modifier
) {
    Column(
        modifier = modifier.fillMaxWidth().padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        Text(
            text = if (snapshot.connected) "${snapshot.deviceName} (${snapshot.fwVersion})" else "Standalone / Disconnected",
            style = MaterialTheme.typography.titleMedium
        )
        Text(
            text = "Mode: ${snapshot.controlMode.wireValue} | state_rev=${snapshot.stateRev} | origin=${snapshot.lastOrigin}",
            style = MaterialTheme.typography.bodyMedium
        )
        Button(onClick = onRequestSnapshot, enabled = snapshot.connected) {
            Text("Sync Authoritative Snapshot")
        }
        Button(
            onClick = { onSetControlMode(FicControlMode.COMPANION_MIRROR) },
            enabled = snapshot.connected
        ) {
            Text("Set Companion Mirror")
        }
    }
}
