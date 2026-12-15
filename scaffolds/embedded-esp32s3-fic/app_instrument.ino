/**
 * @file app_instrument.ino
 * Starter ESP32-S3 field instrument sketch built on Field_Instrument_Core.
 *
 * Invariants:
 *  - Keep static DRAM0 <= 25% (< 80 KB); allocate buffers >= 1 KB in Octal PSRAM.
 *  - Route printf wrappers through fic_log_ctrl_vwrite_raw(fmt, args).
 *  - Never touch Flash/FFat or uncached SD inside LVGL or NimBLE callbacks.
 */

#include <Arduino.h>
#include <esp_heap_caps.h>
#include <stdarg.h>
#include <Field_Instrument_Core.h>
#include <boards/waveshare_s3_35b.h>

static constexpr const char *APP_ID = "INST";
static constexpr const char *FW_SEMVER = "0.1.0";

/* Dual-layer OTA tag prevents flashing mismatched instrument binaries */
FIC_DEFINE_OTA_TAG("INST", "waveshare_s3_35b", "0.1.0");

static void instrument_log_printf(const char *fmt, ...) {
    va_list args;
    va_start(args, fmt);
    fic_log_ctrl_vwrite_raw(fmt, args);
    va_end(args);
}

static void build_instrument_ui(void) {
    /* Wrap bulk LVGL widget allocations so large UI trees land in Octal PSRAM */
    heap_caps_malloc_extmem_enable(64);
    /* TODO: create LVGL tiles and magenta #E040FB REM consent indicator */
    heap_caps_malloc_extmem_enable(4096);
}

void setup() {
    Serial.begin(115200);

    /* Stage 1: Early-boot lifecycle & PSRAM logger before I2C/RTC/SD init */
    fic_device_life_init();
    fic_log_ctrl_early_init();
    fic_device_life_emit_boot_records();

    /* Initialize board I2C (with 18-clock SCL recovery), display, and touch */
    /* TODO: call Field_Instrument_Core board/storage init helpers */

    build_instrument_ui();

    /* Print internal free (>= 150 KB) and largest block (>= 65-80 KB) */
    instrument_log_printf("[MEM] Post-Setup Heap: free=%u largest=%u\n",
                          (unsigned)heap_caps_get_free_size(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT),
                          (unsigned)heap_caps_get_largest_free_block(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT));

    fic_device_life_note_phase("RUN");
}

void loop() {
    /* Core 1 Priority-1 background duties only: Serial commands, SD flush, debounced save */
    fic_cmd_poll_serial(&Serial);
    fic_log_ctrl_flush();
    fic_log_ctrl_tick();
    delay(10);
}
