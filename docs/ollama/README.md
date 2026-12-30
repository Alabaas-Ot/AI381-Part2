# FREHAT-0 — Ollama LLM Service on Kubernetes

## الموارد المطلوبة (مطابقة لـ k8s/ollama/deployment.yaml)
- Namespace: `default`
- Storage: PVC `20Gi` على `/root/.ollama` (`ollama-models-pvc`)
- CPU / RAM:
  - `requests`: `cpu: "1"`، `memory: "2Gi"`
  - `limits`: `cpu: "2"`، `memory: "5Gi"`

## الموديل المعتمد
- `qwen2.5:3b` (متوافق مع `llm/choose_model.py` في Lab 6 لتوحيد إعداد CPU)

## التشغيل والتحقق الفعلي
1. تطبيق الموارد وانتظار الجاهزية، ثم سحب الموديل والتحقق من التوليد عبر:
   `.\scripts\ollama\pull-and-verify.ps1 -Model qwen2.5:3b -Namespace default`
2. السكربت ينفّذ:
   - `kubectl apply` لـ `pvc.yaml` و`deployment.yaml` و`service.yaml`
   - `kubectl rollout status` و`kubectl wait --for=condition=Ready`
   - `ollama pull qwen2.5:3b` و`ollama list`
   - `POST /api/generate` (`stream: false`) عبر Pod مؤقت ويتأكد من وجود `response` غير فارغ مع إيقاف فوري عند أي خطأ
3. متغير البيئة للـ Agent داخل الكلاستر: `OLLAMA_BASE_URL=http://ollama:11434`

## البديل عند ضغط الذاكرة (Docker Compose بجانب Minikube)
- إذا تعذّر تشغيل موديل `3B` داخل Minikube بسبب الذاكرة، شغّل Ollama عبر Docker Compose على المضيف/الشبكة المحلية واضبط `OLLAMA_BASE_URL` في الـ Agent ليشير إلى endpoint الحاوية (مثلاً `[http://host.docker.internal:11434](http://host.docker.internal:11434)` أو عنوان الخدمة على الشبكة المشتركة).

## سجل آخر تحقق فعلي (حدّثه بعد التشغيل)
- Pod: `<pod-name>` (`1/1 Running` على `minikube`)
- Model: `qwen2.5:3b` (ظاهر في `ollama list`)
- Generate: `VERIFY OK (<pod-name>): <response>`
