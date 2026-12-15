/**
 * @file lv_conf.h
 * Minimal LVGL v9 configuration baseline for Field_Instrument_Core ESP32-S3 targets.
 * Keep LV_USE_FLOAT = 0 to avoid DRAM0 bloat and enforce snprintf() formatting.
 */
#if 1
#ifndef LV_CONF_H
#define LV_CONF_H

#define LV_COLOR_DEPTH 16

/* Route LVGL allocations through standard malloc (wrapped by heap_caps_malloc_extmem_enable) */
#define LV_USE_STDLIB_MALLOC LV_STDLIB_CLIB
#define LV_USE_STDLIB_STRING LV_STDLIB_CLIB
#define LV_USE_STDLIB_SPRINTF LV_STDLIB_CLIB

/* Mandatory invariant: disable float printf inside LVGL */
#define LV_USE_FLOAT 0

/* Enable PSRAM-friendly font and widget defaults as needed per instrument */
#define LV_FONT_MONTSERRAT_14 1
#define LV_FONT_MONTSERRAT_18 1
#define LV_FONT_MONTSERRAT_24 1

#endif /* LV_CONF_H */
#endif
