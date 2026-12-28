param(
  [string]$Model = "llama3.2:3b",
  [string]$Namespace = "default"
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

function Assert-LastExitCode {
  param([string]$Step)
  if ($LASTEXITCODE -ne 0) {
    throw "Step failed (exit code $LASTEXITCODE): $Step"
  }
}

kubectl apply -f k8s/ollama/pvc.yaml -n $Namespace
Assert-LastExitCode "kubectl apply pvc.yaml"

kubectl apply -f k8s/ollama/deployment.yaml -n $Namespace
Assert-LastExitCode "kubectl apply deployment.yaml"

kubectl apply -f k8s/ollama/service.yaml -n $Namespace
Assert-LastExitCode "kubectl apply service.yaml"

kubectl rollout status deployment/ollama -n $Namespace --timeout=240s
Assert-LastExitCode "kubectl rollout status"

kubectl wait --for=condition=Ready pod -l app=ollama -n $Namespace --timeout=240s
Assert-LastExitCode "kubectl wait Ready"

$Pod = (kubectl get pod -l app=ollama -n $Namespace -o jsonpath="{.items[0].metadata.name}").Trim()
Assert-LastExitCode "kubectl get pod"
if ([string]::IsNullOrWhiteSpace($Pod)) {
  throw "No Ollama pod found in namespace '$Namespace'"
}

kubectl exec -n $Namespace $Pod -- ollama pull $Model
Assert-LastExitCode "ollama pull $Model"

kubectl exec -n $Namespace $Pod -- ollama list
Assert-LastExitCode "ollama list"

kubectl delete pod agent-gen-test -n $Namespace --ignore-not-found --wait=true | Out-Null

$Payload = @{
  model  = $Model
  prompt = "Say ok"
  stream = $false
} | ConvertTo-Json -Compress

$PayloadB64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($Payload))
$ShScript = "set -e; echo '$PayloadB64' | base64 -d > /tmp/gen.json; curl -sfS -X POST http://ollama:11434/api/generate -H 'Content-Type: application/json' -d @/tmp/gen.json | tr -d '\r\n'; printf '\n'"

$CmdLine = "kubectl run agent-gen-test --rm -i --restart=Never --image=curlimages/curl -n $Namespace -- sh -c `"$ShScript`" 2>&1"
$RawOutput = & cmd.exe /d /s /c $CmdLine
$ExitCode = $LASTEXITCODE

if ($ExitCode -ne 0) {
  throw "POST /api/generate failed (exit code $ExitCode):`n$($RawOutput -join "`n")"
}

$Joined = ($RawOutput | ForEach-Object { $_.ToString() }) -join ""
$Match = [regex]::Match($Joined, '\{"model":.*?"done":true.*?\}', [System.Text.RegularExpressions.RegexOptions]::Singleline)
if (-not $Match.Success) {
  throw "Could not extract JSON response from kubectl run output:`n$($RawOutput -join "`n")"
}

$GenObj = $Match.Value | ConvertFrom-Json
if (-not $GenObj -or [string]::IsNullOrWhiteSpace([string]$GenObj.response)) {
  throw "POST /api/generate returned empty or missing 'response' field: $($Match.Value)"
}

Write-Output "VERIFY OK ($Pod): $($GenObj.response.Trim())"
