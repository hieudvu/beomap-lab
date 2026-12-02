# Runs on the Colab VM (piped to `colab ssh -s NAME -- bash`). Idempotent: skips work already done.
set -e
cd /content
[ -d ComfyUI ] || git clone -q --depth 1 https://github.com/Comfy-Org/ComfyUI.git
cd ComfyUI
if [ ! -f /content/.h3_deps ]; then
  pip install -q -r requirements.txt 2>&1 | tail -2
  pip install -q -U "huggingface_hub[hf_xet]" 2>&1 | tail -1
  touch /content/.h3_deps
fi
CUDA_MAJOR=$(python -c "import torch;print((torch.version.cuda or '0').split('.')[0])")
if [ "$CUDA_MAJOR" -ge 13 ]; then Q=int8_convrot; else Q=fp8_scaled; fi
UNET=minimax_h3_ref2va_pruned_$Q.safetensors
# A100 (40/80 GB): the non-pruned DiT (34 GB int8) gives better quality; only int8_convrot exists unpruned
VRAM_GB=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits | head -1 | awk '{print int($1/1024)}')
if [ "$Q" = int8_convrot ] && [ "$VRAM_GB" -ge 39 ]; then UNET=minimax_h3_ref2va_int8_convrot.safetensors; fi
echo "vram ${VRAM_GB} GB"
UNET2=minimax_h3_fl2va_pruned_$Q.safetensors  # chained gens (first frame = last frame of the previous take)
LORA2=minimax_h3_fl2v_turbo_8step_v1.2_768p_comfyui_bf16.safetensors
echo "torch cuda $CUDA_MAJOR -> $UNET + $UNET2"
H=/content/hf; M=/content/ComfyUI/models
hf download Comfy-Org/MiniMax-H3 \
  diffusion_models/$UNET \
  diffusion_models/$UNET2 \
  text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors \
  vae/minimax_h3_video_vae_fp16.safetensors \
  vae/minimax_h3_audio_vae_fp32.safetensors \
  --local-dir $H/comfy-h3 >/dev/null
hf download lightx2v/Minimax-h3-Turbo minimax_h3_ref2v_turbo_8step_v1.1_768p_comfyui_bf16.safetensors $LORA2 --local-dir $H/turbo >/dev/null
ln -sf $H/comfy-h3/diffusion_models/$UNET $M/diffusion_models/
ln -sf $H/comfy-h3/diffusion_models/$UNET2 $M/diffusion_models/
ln -sf $H/turbo/$LORA2 $M/loras/
ln -sf $H/comfy-h3/text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors $M/text_encoders/
ln -sf $H/comfy-h3/vae/minimax_h3_video_vae_fp16.safetensors $M/vae/
ln -sf $H/comfy-h3/vae/minimax_h3_audio_vae_fp32.safetensors $M/vae/
ln -sf $H/turbo/minimax_h3_ref2v_turbo_8step_v1.1_768p_comfyui_bf16.safetensors $M/loras/
ls -laL $M/diffusion_models $M/text_encoders $M/vae $M/loras | grep safetensors | awk '{printf "%.1f GB %s\n", $5/1e9, $NF}'
echo SETUP_OK
