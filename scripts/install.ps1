# resume-04 installer: link this skill into every agent's skills folder on this PC.
# Usage:
#   powershell -ExecutionPolicy Bypass -File scripts\install.ps1
#   powershell -ExecutionPolicy Bypass -File scripts\install.ps1 -Copy   # copy instead of link
param(
    [string]$SkillDir = (Split-Path -Parent $PSScriptRoot),
    [switch]$Copy
)

$ErrorActionPreference = "Stop"
$SkillDir = (Resolve-Path $SkillDir).Path
$SkillName = Split-Path -Leaf $SkillDir
$userHome = $env:USERPROFILE

# agent name -> skills folder relative to %USERPROFILE%
$agents = @(
    @{ Name = "ZCode";      Rel = ".zcode\skills" },
    @{ Name = "Claude Code";Rel = ".claude\skills" },
    @{ Name = "Qwen Code";  Rel = ".qwen\skills" },
    @{ Name = "Trae CN";    Rel = ".trae-cn\skills" },
    @{ Name = "Qoder";      Rel = ".qoder\skills" },
    @{ Name = "WorkBuddy";  Rel = ".workbuddy\skills" },
    @{ Name = "MiniMax";    Rel = ".minimax\skills" },
    @{ Name = "Continue";   Rel = ".continue\skills" },
    @{ Name = "Codex";      Rel = ".codex\skills" }
)

Write-Host "resume-04 source : $SkillDir"
Write-Host ""

foreach ($a in $agents) {
    $agentRoot = Join-Path $userHome (Split-Path -Parent $a.Rel)
    if (-not (Test-Path $agentRoot)) {
        Write-Host "[skip]   $($a.Name): $agentRoot not found"
        continue
    }
    $skillsDir = Join-Path $userHome $a.Rel
    if (-not (Test-Path $skillsDir)) {
        New-Item -ItemType Directory -Path $skillsDir -Force | Out-Null
    }
    $link = Join-Path $skillsDir $SkillName

    if (Test-Path $link) {
        $item = Get-Item $link -Force
        if ($item.LinkType) {
            Remove-Item $link -Force
        } else {
            Write-Host "[skip]   $($a.Name): $link exists and is not a link (not overwritten)"
            continue
        }
    }

    if (-not $Copy) {
        try {
            New-Item -ItemType Junction -Path $link -Target $SkillDir -ErrorAction Stop | Out-Null
            Write-Host "[linked] $($a.Name): $link"
            continue
        } catch {
            Write-Host "[warn]   $($a.Name): junction failed ($($_.Exception.Message)); copying..."
        }
    }

    try {
        Copy-Item -Recurse -Force $SkillDir $link
        Write-Host "[copied] $($a.Name): $link"
    } catch {
        Write-Host "[fail]   $($a.Name): $($_.Exception.Message)"
    }
}

Write-Host ""
Write-Host "Done. Restart the agent (or reload its skills) to pick up 'resume-04'."
