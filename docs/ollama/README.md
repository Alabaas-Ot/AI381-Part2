# FREHAT-0 — Ollama LLM Service on Kubernetes

## الموارد المطلوبة
- Namespace: default
- Storage: PVC 20Gi على /root/.ollama (Bound)
- CPU / RAM (Minikube): Requests 500m CPU / 2Gi، Limits 2 CPU / 4Gi (يُنصح بـ Minikube 2+ vCPU و 6-8 GiB RAM للـ node)

## الموديل المثبت
- llama3.2:3b (Q4_K_M, ~2.0 GB, capabilities: completion, tools)

## التشغيل والربط مع الـ Agent
- تطبيق الملفات من k8s/ollama/
- سحب الموديل والتحقق عبر scripts/ollama/pull-and-verify.ps1
- متغير البيئة المقترح للـ Agent: OLLAMA_BASE_URL=http://ollama:11434
- التحقق من الجاهزية: GET /api/tags و POST /api/generate

## التشغيل من WSL
- عبر PowerShell من داخل WSL:
  `powershell.exe -ExecutionPolicy Bypass -File .\scripts\ollama\pull-and-verify.ps1 -Model llama3.2:3b -Namespace default`
- أو عبر `pwsh` إذا كان مثبتاً في WSL (تأكد من ضبط `KUBECONFIG` إذا لزم).

## اختبار التوليد (POST /api/generate)
kubectl run agent-gen-test --rm -i --restart=Never -n default --image=curlimages/curl -- -sS -X POST http://ollama:11434/api/generate -H "Content-Type: application/json" -d '{"model":"llama3.2:3b","prompt":"Say ok","stream":false}'
