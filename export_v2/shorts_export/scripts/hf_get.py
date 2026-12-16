from huggingface_hub import snapshot_download
p = snapshot_download("ResembleAI/chatterbox", allow_patterns=["*.safetensors","*.json","*.pt","*.model"])
print(p)
