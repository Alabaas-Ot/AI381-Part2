param(
  [string]$Model = "llama3.2:3b",
  [string]$Namespace = "default"
)

kubectl apply -f k8s/ollama/pvc.yaml -n $Namespace
kubectl apply -f k8s/ollama/deployment.yaml -n $Namespace
kubectl apply -f k8s/ollama/service.yaml -n $Namespace

kubectl rollout status deployment/ollama -n $Namespace --timeout=240s
kubectl wait --for=condition=Ready pod -l app=ollama -n $Namespace --timeout=240s

$Pod = kubectl get pod -l app=ollama -n $Namespace -o jsonpath="{.items[0].metadata.name}"
kubectl exec -n $Namespace $Pod -- ollama pull $Model
kubectl exec -n $Namespace $Pod -- ollama list

kubectl run agent-net-test --rm -i --tty --image=curlimages/curl --restart=Never -n $Namespace -- curl -sS http://ollama:11434/api/tags
