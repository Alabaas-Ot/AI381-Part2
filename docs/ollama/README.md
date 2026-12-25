# FREHAT-0 — Ollama LLM Service on Kubernetes

## الموارد المطلوبة
- Namespace: default
- Storage: PVC 20Gi على /root/.ollama (Bound)
- CPU / RAM (الاختبار الحالي على Minikube): Requests 1 CPU / 2Gi، Limits 2 CPU / 5Gi

## الموديل المثبت
- llama3.2:3b (Q4_K_M, ~2.0 GB, capabilities: completion, tools)

## التشغيل والربط مع الـ Agent
- تطبيق الملفات من k8s/ollama/
- سحب الموديل عبر scripts/ollama/pull-and-verify.ps1
- عنوان الخدمة داخل الكلاستر: http://ollama:11434
- التحقق من الجاهزية: GET /api/tags و POST /api/generate
