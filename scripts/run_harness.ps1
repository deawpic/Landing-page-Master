# Landing-page-Master Automation Runner (Windows PowerShell 5.1+)
param(
    [ValidateSet("catalog", "bench", "perf", "audit-docs", "all")]
    [string]$Mode = "all"
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

function Run-Step {
    param([string]$Label, [scriptblock]$Action)
    Write-Host "=== $Label ==="
    & $Action
    if ($LASTEXITCODE -ne 0) {
        throw "Step '$Label' failed with exit code $LASTEXITCODE"
    }
}

if ($Mode -eq "catalog" -or $Mode -eq "all") {
    Run-Step "Archetype Catalog" { python -m harness.cli catalog }
}

if ($Mode -eq "audit-docs" -or $Mode -eq "all") {
    $docs = @(
        "README.md",
        "AGENTS.md",
        "docs\architecture\landing-page-harness.md",
        "docs\policies\unittest-policy.md",
        ".agents\skills\landing-page-architect\SKILL.md",
        "prompts\awesome_frontend\ATTRIBUTION.md"
    )
    foreach ($d in $docs) {
        Run-Step "Audit Doc: $d" { python -m harness.cli audit-doc --path $d }
    }
}

if ($Mode -eq "bench" -or $Mode -eq "all") {
    Run-Step "Offline Benchmark Evaluation" { python evals\eval_benchmarks.py }
}

if ($Mode -eq "perf" -or $Mode -eq "all") {
    Run-Step "Tier-0 Cache Performance Probe" { python evals\run_performance_bench.py }
}

Write-Host "=== Landing-page-Master Pipeline Complete ==="
