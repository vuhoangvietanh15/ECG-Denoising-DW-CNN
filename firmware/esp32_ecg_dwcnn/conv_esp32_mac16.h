#ifndef CONV_ESP32_MAC16_H_
#define CONV_ESP32_MAC16_H_

#include <cstddef>
#include <cstdint>
#include "tensorflow/lite/c/common.h"

namespace tflite {

/**
 * Initialize runtime scratch buffers and Core 0 worker task for the
 * Xtensa LX6 MAC16 CONV_2D fast path. Call once before AllocateTensors()/Invoke().
 * Safe to call even if allocation fails (falls back gracefully to reference C).
 */
bool ConvMac16InitRuntime();

/** Enable or disable the fast MAC16 kernel (false forces TFLite reference kernel). */
void ConvMac16SetEnabled(bool enabled);

/** Enable or disable dual-core (Core 0 + Core 1) channel splitting. */
void ConvMac16SetDualCore(bool dual_core);

/** Expose raw MAC16 dot-product kernel for on-chip unit testing vs reference C. */
int32_t ConvMac16DotProduct(const int16_t* w_i16, const int16_t* x_i16,
                            int n_elems, int32_t init_acc);

/** Reset and read per-invoke fast-path vs fallback CONV_2D call counters. */
void ConvMac16ResetStats();
void ConvMac16GetStats(uint32_t* fast_calls, uint32_t* fallback_calls);

/** Custom TfLiteRegistration compatible with MicroMutableOpResolver::AddConv2D(). */
TfLiteRegistration Register_CONV_2D_MAC16();

}  // namespace tflite

#endif  // CONV_ESP32_MAC16_H_
