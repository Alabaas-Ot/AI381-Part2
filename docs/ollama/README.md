# FREHAT-0 — Ollama LLM Service on Kubernetes

## الموارد المطلوبة
- Storage: PVC 20Gi على /root/.ollama
- CPU / RAM: Requests 2 CPU / 6Gi، Limits 4 CPU / 12Gi

## التشغيل والربط مع الـ Agent
- تطبيق الملفات من k8s/ollama/
- سحب الموديل عبر scripts/ollama/pull-and-verify.ps1
- عنوان الخدمة داخل الكلاستر: http://ollama:11434
