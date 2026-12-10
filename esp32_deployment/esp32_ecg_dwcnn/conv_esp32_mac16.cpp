#include "conv_esp32_mac16.h"

#include <Arduino.h>
#include <algorithm>
#include <cstddef>
#include <cstring>

#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include "freertos/task.h"

#include "tensorflow/lite/c/builtin_op_data.h"
#include "tensorflow/lite/kernels/internal/common.h"
#include "tensorflow/lite/kernels/internal/tensor_ctypes.h"
#include "tensorflow/lite/micro/kernels/conv.h"
#include "tensorflow/lite/micro/kernels/kernel_util.h"

namespace tflite {
namespace {

// Holds TFLite Conv metadata plus precomputed input_offset weight sums.
struct OpDataConvFast {
  OpDataConv base;
  int32_t* effective_bias;
  bool can_use_fast_1d;
  int input_width;
  int input_depth;
  int filter_width;
  int output_width;
  int output_depth;
  int stride_width;
  int pad_left;
  int pad_right;
};

static_assert(offsetof(OpDataConvFast, base) == 0,
              "OpDataConv base must be at offset 0 for fallback compatibility");

constexpr int kMaxUnpackedInputElems = 18432;  // Covers (128+2)*128 and (256+2)*64 + tail
constexpr int kMaxFilterElems = 512;           // Covers 3*128 = 384 + tail padding
constexpr int kWorkerMinChannels = 16;

alignas(4) int16_t* g_input_i16 = nullptr;
bool g_fast_enabled = true;
bool g_dual_core_enabled = true;
uint32_t g_fast_calls = 0;
uint32_t g_fallback_calls = 0;

TaskHandle_t g_worker_task = nullptr;
SemaphoreHandle_t g_worker_done_sem = nullptr;

struct WorkerJob {
  const int8_t* filter_data;
  const int16_t* input_i16;
  const int32_t* eff_bias;
  const int32_t* out_mult;
  const int32_t* out_shift;
  int8_t* output_data;
  int ch_start;
  int ch_end;
  int out_width;
  int out_depth;
  int stride_width;
  int input_depth;
  int k_cin;
  int32_t out_zp;
  int32_t act_min;
  int32_t act_max;
};

WorkerJob g_worker_job = {};

/**
 * Xtensa LX6 MAC16 dot product: 4 MACs per 4-instruction LOOPNEZ cycle.
 * Requires w_i16 and x_i16 to be 4-byte aligned with at least 2 extra trailing
 * int16_t elements (4 bytes) so LDINC's final prefetch stays strictly in bounds.
 */
IRAM_ATTR __attribute__((always_inline, optimize("O3")))
inline int32_t dot_mac16_quads(const int16_t* w_i16, const int16_t* x_i16,
                               int n_elems, int32_t init_acc) {
  int32_t acc = init_acc;
  const int32_t hi = (init_acc < 0) ? -1 : 0;
  // LDINC pre-increments address by +4 before reading 32 bits.
  const int32_t* pw = reinterpret_cast<const int32_t*>(w_i16) - 1;
  const int32_t* px = reinterpret_cast<const int32_t*>(x_i16) - 1;
  const int n_quads = n_elems >> 2;

  asm volatile(
      "wsr.acclo %[acc]\n"
      "wsr.acchi %[hi]\n"
      "esync\n"
      "ldinc m0, %[pw]\n"
      "ldinc m2, %[px]\n"
      "loopnez %[nq], 1f\n"
      "mula.dd.ll.ldinc m1, %[pw], m0, m2\n"
      "mula.dd.hh.ldinc m3, %[px], m0, m2\n"
      "mula.dd.ll.ldinc m0, %[pw], m1, m3\n"
      "mula.dd.hh.ldinc m2, %[px], m1, m3\n"
      "1:\n"
      "rsr.acclo %[acc]\n"
      : [acc] "+r"(acc), [pw] "+r"(pw), [px] "+r"(px)
      : [nq] "r"(n_quads), [hi] "r"(hi)
      : "memory");
  return acc;
}

IRAM_ATTR __attribute__((optimize("O3")))
void run_channel_range(const WorkerJob& job) {
  alignas(4) int16_t w_i16[kMaxFilterElems + 4];
  const int k_cin = job.k_cin;
  w_i16[k_cin] = 0;
  w_i16[k_cin + 1] = 0;
  w_i16[k_cin + 2] = 0;
  w_i16[k_cin + 3] = 0;

  const bool use_asm = ((k_cin & 3) == 0) && (k_cin >= 4);
  const int in_step = job.stride_width * job.input_depth;
  const int out_stride = job.out_depth;

  for (int oc = job.ch_start; oc < job.ch_end; ++oc) {
    const int8_t* flt_row = job.filter_data + oc * k_cin;
    for (int i = 0; i < k_cin; ++i) {
      w_i16[i] = static_cast<int16_t>(flt_row[i]);
    }

    const int32_t bias_val = job.eff_bias[oc];
    const int32_t mult = job.out_mult[oc];
    const int32_t shift = job.out_shift[oc];
    const int16_t* x_ptr = job.input_i16;
    int8_t* out_ptr = job.output_data + oc;

    if (use_asm) {
      for (int ox = 0; ox < job.out_width; ++ox) {
        int32_t acc = dot_mac16_quads(w_i16, x_ptr, k_cin, bias_val);
        acc = MultiplyByQuantizedMultiplier(acc, mult, shift);
        acc += job.out_zp;
        if (acc < job.act_min) acc = job.act_min;
        if (acc > job.act_max) acc = job.act_max;
        *out_ptr = static_cast<int8_t>(acc);
        x_ptr += in_step;
        out_ptr += out_stride;
      }
    } else {
      for (int ox = 0; ox < job.out_width; ++ox) {
        int32_t acc = bias_val;
        for (int i = 0; i < k_cin; ++i) {
          acc += static_cast<int32_t>(w_i16[i]) * static_cast<int32_t>(x_ptr[i]);
        }
        acc = MultiplyByQuantizedMultiplier(acc, mult, shift);
        acc += job.out_zp;
        if (acc < job.act_min) acc = job.act_min;
        if (acc > job.act_max) acc = job.act_max;
        *out_ptr = static_cast<int8_t>(acc);
        x_ptr += in_step;
        out_ptr += out_stride;
      }
    }
  }
}

void core0_worker_loop(void* /*arg*/) {
  while (true) {
    ulTaskNotifyTake(pdTRUE, portMAX_DELAY);
    run_channel_range(g_worker_job);
    xSemaphoreGive(g_worker_done_sem);
  }
}

__attribute__((optimize("O3")))
void unpack_and_pad_input(const int8_t* src, int in_w, int in_c,
                          int pad_left, int pad_right, int16_t pad_val,
                          int16_t* dst) {
  const int left_elems = pad_left * in_c;
  for (int i = 0; i < left_elems; ++i) {
    dst[i] = pad_val;
  }
  int16_t* body = dst + left_elems;
  const int body_elems = in_w * in_c;
  for (int i = 0; i < body_elems; ++i) {
    body[i] = static_cast<int16_t>(src[i]);
  }
  const int right_elems = pad_right * in_c;
  int16_t* tail = body + body_elems;
  for (int i = 0; i < right_elems; ++i) {
    tail[i] = pad_val;
  }
  // +4 safety tail for LDINC final prefetch
  for (int i = 0; i < 4; ++i) {
    tail[right_elems + i] = 0;
  }
}

void* ConvFastInit(TfLiteContext* context, const char* /*buffer*/, size_t /*length*/) {
  TFLITE_DCHECK(context->AllocatePersistentBuffer != nullptr);
  void* ptr = context->AllocatePersistentBuffer(context, sizeof(OpDataConvFast));
  if (ptr) {
    memset(ptr, 0, sizeof(OpDataConvFast));
  }
  return ptr;
}

TfLiteStatus ConvFastPrepare(TfLiteContext* context, TfLiteNode* node) {
  TFLITE_DCHECK(node->user_data != nullptr);
  TFLITE_DCHECK(node->builtin_data != nullptr);

  OpDataConvFast* fast = static_cast<OpDataConvFast*>(node->user_data);
  OpDataConv* data = &fast->base;
  const auto& params = *(static_cast<const TfLiteConvParams*>(node->builtin_data));
  MicroContext* micro_context = GetMicroContext(context);

  TfLiteTensor* output = micro_context->AllocateTempOutputTensor(node, kConvOutputTensor);
  TF_LITE_ENSURE(context, output != nullptr);
  TfLiteTensor* input = micro_context->AllocateTempInputTensor(node, kConvInputTensor);
  TF_LITE_ENSURE(context, input != nullptr);
  TfLiteTensor* filter = micro_context->AllocateTempInputTensor(node, kConvWeightsTensor);
  TF_LITE_ENSURE(context, filter != nullptr);
  TfLiteTensor* bias = (node->inputs->size == 3)
                           ? micro_context->AllocateTempInputTensor(node, kConvBiasTensor)
                           : nullptr;

  const int input_width = input->dims->data[2];
  const int input_height = input->dims->data[1];
  const int filter_width = filter->dims->data[2];
  const int filter_height = filter->dims->data[1];
  const int output_width = output->dims->data[2];
  const int output_height = output->dims->data[1];
  const int num_channels = filter->dims->data[kConvQuantizedDimension];

  data->per_channel_output_multiplier = static_cast<int32_t*>(
      context->AllocatePersistentBuffer(context, num_channels * sizeof(int32_t)));
  data->per_channel_output_shift = static_cast<int32_t*>(
      context->AllocatePersistentBuffer(context, num_channels * sizeof(int32_t)));
  fast->effective_bias = static_cast<int32_t*>(
      context->AllocatePersistentBuffer(context, num_channels * sizeof(int32_t)));
  TF_LITE_ENSURE(context, data->per_channel_output_multiplier != nullptr);
  TF_LITE_ENSURE(context, data->per_channel_output_shift != nullptr);
  TF_LITE_ENSURE(context, fast->effective_bias != nullptr);

  bool affine_zp_zero = true;
  if (input->type == kTfLiteInt8 || input->type == kTfLiteInt16) {
    TF_LITE_ENSURE_EQ(context, filter->quantization.type, kTfLiteAffineQuantization);
    const auto* affine =
        static_cast<TfLiteAffineQuantization*>(filter->quantization.params);
    TFLITE_DCHECK(affine != nullptr && affine->scale != nullptr && affine->zero_point != nullptr);
    TF_LITE_ENSURE(context, affine->scale->size == 1 || affine->scale->size == num_channels);
    for (int i = 0; i < affine->zero_point->size; ++i) {
      if (affine->zero_point->data[i] != 0) {
        affine_zp_zero = false;
        break;
      }
    }
  }

  TF_LITE_ENSURE_STATUS(CalculateOpDataConv(
      context, node, params, input_width, input_height, filter_width,
      filter_height, output_width, output_height, input->type, data));

  const bool all_flt_zp_zero = affine_zp_zero && (data->filter_zero_point == 0);

  const int batches = input->dims->data[0];
  const int input_depth = input->dims->data[3];
  const int filter_input_depth = filter->dims->data[3];
  const int pad_left = data->padding.width;
  const int max_in_x =
      (output_width - 1) * params.stride_width - pad_left +
      (filter_width - 1) * params.dilation_width_factor;
  const int pad_right = (max_in_x >= input_width) ? (max_in_x - input_width + 1) : 0;
  const int padded_elems = (pad_left + input_width + pad_right) * input_depth + 4;
  const int k_cin = filter_width * filter_input_depth;

  fast->input_width = input_width;
  fast->input_depth = input_depth;
  fast->filter_width = filter_width;
  fast->output_width = output_width;
  fast->output_depth = num_channels;
  fast->stride_width = params.stride_width;
  fast->pad_left = pad_left;
  fast->pad_right = pad_right;

  fast->can_use_fast_1d =
      (input->type == kTfLiteInt8) && (filter->type == kTfLiteInt8) &&
      (output->type == kTfLiteInt8) &&
      (batches == 1) && (input_height == 1) && (filter_height == 1) &&
      (output_height == 1) && (params.stride_height == 1) &&
      (params.dilation_width_factor == 1) && (params.dilation_height_factor == 1) &&
      (data->padding.height == 0) && (input_depth == filter_input_depth) &&
      all_flt_zp_zero &&
      (padded_elems <= kMaxUnpackedInputElems) &&
      (k_cin <= kMaxFilterElems);

  if (fast->can_use_fast_1d) {
    const int8_t* flt_data = tflite::GetTensorData<int8_t>(filter);
    const int32_t* bias_data =
        bias ? tflite::GetTensorData<int32_t>(bias) : nullptr;
    const int32_t input_offset = -data->input_zero_point;
    for (int oc = 0; oc < num_channels; ++oc) {
      int32_t w_sum = 0;
      const int8_t* row = flt_data + oc * k_cin;
      for (int i = 0; i < k_cin; ++i) {
        w_sum += static_cast<int32_t>(row[i]);
      }
      fast->effective_bias[oc] =
          (bias_data ? bias_data[oc] : 0) + input_offset * w_sum;
    }
  }

  if (bias) micro_context->DeallocateTempTfLiteTensor(bias);
  micro_context->DeallocateTempTfLiteTensor(filter);
  micro_context->DeallocateTempTfLiteTensor(input);
  micro_context->DeallocateTempTfLiteTensor(output);
  return kTfLiteOk;
}

TfLiteStatus ConvFastEval(TfLiteContext* context, TfLiteNode* node) {
  const OpDataConvFast* fast = static_cast<const OpDataConvFast*>(node->user_data);

  if (!g_fast_enabled || !fast->can_use_fast_1d || g_input_i16 == nullptr) {
    ++g_fallback_calls;
    // Delegate unmodified Eval via built-in TFLite reference kernel.
    // Note: OpDataConv is the first member of OpDataConvFast, layout-compatible.
    static const TfLiteRegistration kRefConv = Register_CONV_2D();
    return kRefConv.invoke(context, node);
  }
  ++g_fast_calls;

  const TfLiteEvalTensor* input = tflite::micro::GetEvalInput(context, node, kConvInputTensor);
  const TfLiteEvalTensor* filter = tflite::micro::GetEvalInput(context, node, kConvWeightsTensor);
  TfLiteEvalTensor* output = tflite::micro::GetEvalOutput(context, node, kConvOutputTensor);

  const int8_t* in_data = tflite::micro::GetTensorData<int8_t>(input);
  const int8_t* flt_data = tflite::micro::GetTensorData<int8_t>(filter);
  int8_t* out_data = tflite::micro::GetTensorData<int8_t>(output);

  unpack_and_pad_input(in_data, fast->input_width, fast->input_depth,
                       fast->pad_left, fast->pad_right,
                       static_cast<int16_t>(fast->base.input_zero_point),
                       g_input_i16);

  const int k_cin = fast->filter_width * fast->input_depth;
  const int out_depth = fast->output_depth;

  WorkerJob base_job = {};
  base_job.filter_data = flt_data;
  base_job.input_i16 = g_input_i16;
  base_job.eff_bias = fast->effective_bias;
  base_job.out_mult = fast->base.per_channel_output_multiplier;
  base_job.out_shift = fast->base.per_channel_output_shift;
  base_job.output_data = out_data;
  base_job.out_width = fast->output_width;
  base_job.out_depth = out_depth;
  base_job.stride_width = fast->stride_width;
  base_job.input_depth = fast->input_depth;
  base_job.k_cin = k_cin;
  base_job.out_zp = fast->base.output_zero_point;
  base_job.act_min = fast->base.output_activation_min;
  base_job.act_max = fast->base.output_activation_max;

  const bool split_cores = g_dual_core_enabled &&
                           (g_worker_task != nullptr) &&
                           (g_worker_done_sem != nullptr) &&
                           (out_depth >= kWorkerMinChannels);

  if (split_cores) {
    const int mid = out_depth / 2;
    g_worker_job = base_job;
    g_worker_job.ch_start = 0;
    g_worker_job.ch_end = mid;
    xTaskNotifyGive(g_worker_task);

    base_job.ch_start = mid;
    base_job.ch_end = out_depth;
    run_channel_range(base_job);

    xSemaphoreTake(g_worker_done_sem, portMAX_DELAY);
  } else {
    base_job.ch_start = 0;
    base_job.ch_end = out_depth;
    run_channel_range(base_job);
  }

  return kTfLiteOk;
}

}  // namespace

bool ConvMac16InitRuntime() {
  if (!g_input_i16) {
    g_input_i16 = static_cast<int16_t*>(
        malloc(static_cast<size_t>(kMaxUnpackedInputElems) * sizeof(int16_t)));
    if (!g_input_i16) {
      return false;
    }
  }
  if (!g_worker_done_sem) {
    g_worker_done_sem = xSemaphoreCreateBinary();
  }
  if (!g_worker_task && g_worker_done_sem) {
    xTaskCreatePinnedToCore(
        core0_worker_loop, "conv_mac16_c0", 4096, nullptr, 1, &g_worker_task, 0);
  }
  return true;
}

void ConvMac16SetEnabled(bool enabled) { g_fast_enabled = enabled; }

void ConvMac16SetDualCore(bool dual_core) { g_dual_core_enabled = dual_core; }

int32_t ConvMac16DotProduct(const int16_t* w_i16, const int16_t* x_i16,
                            int n_elems, int32_t init_acc) {
  return dot_mac16_quads(w_i16, x_i16, n_elems, init_acc);
}

void ConvMac16ResetStats() {
  g_fast_calls = 0;
  g_fallback_calls = 0;
}

void ConvMac16GetStats(uint32_t* fast_calls, uint32_t* fallback_calls) {
  if (fast_calls) *fast_calls = g_fast_calls;
  if (fallback_calls) *fallback_calls = g_fallback_calls;
}

TfLiteRegistration Register_CONV_2D_MAC16() {
  return tflite::micro::RegisterOp(ConvFastInit, ConvFastPrepare, ConvFastEval);
}

}  // namespace tflite
