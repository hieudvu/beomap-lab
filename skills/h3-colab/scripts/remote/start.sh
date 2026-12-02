# Runs on the Colab VM: start ComfyUI on 127.0.0.1:8188 (once) and wait until it answers.
cd /content/ComfyUI
if ! curl -s -o /dev/null http://127.0.0.1:8188/system_stats; then
  nohup python main.py --listen 127.0.0.1 --port 8188 > /content/comfy.log 2>&1 &
fi
for i in $(seq 1 150); do curl -s -o /dev/null http://127.0.0.1:8188/system_stats && break; sleep 2; done
curl -s http://127.0.0.1:8188/system_stats | head -c 400; echo
curl -s -o /dev/null http://127.0.0.1:8188/system_stats && echo START_OK || { tail -30 /content/comfy.log; exit 1; }
