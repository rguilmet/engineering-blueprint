package com.rguilmet.fic.ble

import kotlinx.coroutines.flow.StateFlow

object FicGattIds {
    const val SERVICE_UUID = "5f494350-0001-4b10-a8e1-464943500001"
    const val CTRL_RX_UUID = "5f494350-0002-4b10-a8e1-464943500001"
    const val CTRL_TX_UUID = "5f494350-0003-4b10-a8e1-464943500001"
    const val STREAM_RX_UUID = "5f494350-0004-4b10-a8e1-464943500001"
    const val STREAM_TX_UUID = "5f494350-0005-4b10-a8e1-464943500001"

    const val FICP_SYNC_0: Byte = 0xAA.toByte()
    const val FICP_SYNC_1: Byte = 0x55
    const val FICP_VERSION: Byte = 0x01
    const val TARGET_MTU: Int = 517
    const val MAX_FRAME_PAYLOAD: Int = 1024
}

enum class FicControlMode(val wireValue: String) {
    STANDALONE("standalone"),
    COMPANION_MIRROR("companion_mirror"),
    SLAVE_DIMMED("slave_dimmed")
}

data class FicInstrumentSnapshot(
    val connected: Boolean = false,
    val deviceType: String = "",
    val deviceName: String = "",
    val fwVersion: String = "",
    val stateRev: Long = 0L,
    val controlMode: FicControlMode = FicControlMode.STANDALONE,
    val lastOrigin: String = "init"
)

interface FicStateStore {
    val state: StateFlow<FicInstrumentSnapshot>

    suspend fun requestSnapshot(section: String = "all"): Result<Unit>
    suspend fun updateConfig(baseRev: Long, settingsJson: String, persist: Boolean = true): Result<Long>
    suspend fun setControlMode(mode: FicControlMode, backlightPct: Int = 85, watchdogMs: Int = 5000): Result<Unit>
}
