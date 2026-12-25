# FREHAT-0 — Ollama LLM Service on Kubernetes

## الموارد المطلوبة
- Namespace: default
- Storage: PVC 20Gi على /root/.ollama (Bound)
- CPU / RAM (الاختبار الحالي على Minikube): Requests 1 CPU / 2Gi، Limits 2 CPU / 5Gi

## الموديل المثبت
- llama3.2:3b (Q4_K_M, ~2.0 GB, capabilities: completion, tools)

## التشغيل والربط مع الـ Agent
- تطبيق الملفات من k8s/ollama/
- سحب الموديل والتحقق عبر scripts/ollama/pull-and-verify.ps1
- متغير البيئة المقترح للـ Agent: OLLAMA_BASE_URL=http://ollama:11434
- التحقق من الجاهزية: GET /api/tags و POST /api/generate

## اختبار التوليد (POST /api/generate)
kubectl run agent-gen-test --rm -i --tty --image=curlimages/curl --restart=Never -n default -- -X POST http://ollama:11434/api/generate -H "Content-Type: application/json" -d '{\"model\":\"llama3.2:3b\",\"prompt\":\"Say ok\",\"stream\":false}'
