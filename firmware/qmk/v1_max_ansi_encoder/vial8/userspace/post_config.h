/* v0.6: goes in <vial-qmk>/users/vial8/post_config.h.
 * QMK reads it after the board's generated config, so these #undefs remove
 * effects that keyboard.json/info.json turns on.
 * Typing Heatmap stays: Keychron's mixed_rgb.c refers to it by name. */
#pragma once
#undef ENABLE_RGB_MATRIX_CYCLE_ALL
#undef ENABLE_RGB_MATRIX_CYCLE_LEFT_RIGHT
#undef ENABLE_RGB_MATRIX_CYCLE_UP_DOWN
#undef ENABLE_RGB_MATRIX_CYCLE_OUT_IN
#undef ENABLE_RGB_MATRIX_CYCLE_OUT_IN_DUAL
#undef ENABLE_RGB_MATRIX_CYCLE_PINWHEEL
#undef ENABLE_RGB_MATRIX_CYCLE_SPIRAL
#undef ENABLE_RGB_MATRIX_DIGITAL_RAIN
#undef ENABLE_RGB_MATRIX_JELLYBEAN_RAINDROPS
