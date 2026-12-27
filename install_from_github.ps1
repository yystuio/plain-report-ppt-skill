param(
    [string]$PkgUrl = "https://raw.githubusercontent.com/yystuio/plain-report-ppt-skill/main/plain-report-ppt.skill",
    [string]$SkillsRoot = (Join-Path $env:APPDATA "kimi-desktop\daimon-share\daimon\skills"),
    [string]$PythonExe = "python",
    [switch]$SkipTests
)

$ErrorActionPreference = "Stop"
$ExpectedSha256 = "5cdb9f949b12e72c09e0d42326122786df443442d18dfe0beb8a4677e90938e3"
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12

$tmpRoot = Join-Path ([System.IO.Path]::GetTempPath()) ("prp_gh_" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $tmpRoot | Out-Null
try {
    $pkgPath = Join-Path $tmpRoot "plain-report-ppt.skill"
    Write-Host "Downloading package from GitHub..."
    $downloaded = $false
    for ($attempt = 1; $attempt -le 3; $attempt++) {
        try {
            Invoke-WebRequest -UseBasicParsing -Uri $PkgUrl -OutFile $pkgPath
            $downloaded = $true
            break
        } catch {
            $statusCode = $null
            if ($_.Exception.Response) { $statusCode = [int]$_.Exception.Response.StatusCode }
            if ($statusCode -eq 429) {
                throw "GitHub rate limit (HTTP 429). Stopping without retry; run again later."
            }
            if ($attempt -eq 3) { throw }
            Write-Host "Transient download error (status=$statusCode), retrying in $($attempt * 3)s..."
            Start-Sleep -Seconds ($attempt * 3)
        }
    }
    if (-not $downloaded) { throw "Download failed." }

    $hash = (Get-FileHash -Algorithm SHA256 $pkgPath).Hash.ToLowerInvariant()
    if ($hash -ne $ExpectedSha256.ToLowerInvariant()) {
        throw "SHA256 mismatch: expected $ExpectedSha256, got $hash"
    }
    Write-Host "Package SHA256 verified."

    # PowerShell 5.1 Expand-Archive requires .zip extension
    $zipPath = Join-Path $tmpRoot "package.zip"
    Copy-Item $pkgPath $zipPath
    $extractDir = Join-Path $tmpRoot "extracted"
    Expand-Archive -Path $zipPath -DestinationPath $extractDir -Force
    $srcDir = Join-Path $extractDir "plain-report-ppt"
    if (-not (Test-Path (Join-Path $srcDir "SKILL.md"))) {
        throw "Invalid package: missing plain-report-ppt/SKILL.md"
    }
    $tplCount = @(Get-ChildItem (Join-Path $srcDir "assets\templates\*.pptx") -ErrorAction SilentlyContinue).Count
    if ($tplCount -ne 5) {
        throw "Invalid package: expected 5 template .pptx files, found $tplCount"
    }

    New-Item -ItemType Directory -Force -Path $SkillsRoot | Out-Null
    $destDir = Join-Path $SkillsRoot "plain-report-ppt"
    if (Test-Path $destDir) {
        $backupRoot = Join-Path (Split-Path $SkillsRoot -Parent) "skill-backups"
        New-Item -ItemType Directory -Force -Path $backupRoot | Out-Null
        $backupDir = Join-Path $backupRoot ("plain-report-ppt-" + (Get-Date -Format "yyyyMMdd-HHmmss"))
        Move-Item $destDir $backupDir
        Write-Host "Backed up existing skill to: $backupDir"
    }
    Copy-Item $srcDir $destDir -Recurse
    Write-Host "Installed skill to: $destDir"

    if (-not $SkipTests) {
        $py = Get-Command $PythonExe -ErrorAction SilentlyContinue
        if ($null -eq $py) {
            Write-Host "WARNING: Python '$PythonExe' not found. Install Python 3.10+ and run: pip install pyyaml"
        } else {
            $firstTpl = Get-ChildItem (Join-Path $destDir "assets\templates\*.pptx") | Select-Object -First 1
            & $PythonExe (Join-Path $destDir "scripts\verify_pptx.py") $firstTpl.FullName
            if ($LASTEXITCODE -ne 0) {
                throw "verify_pptx.py failed on bundled template."
            }

            $specDir = Join-Path $tmpRoot "selftest"
            New-Item -ItemType Directory -Force -Path $specDir | Out-Null
            $specJson = Join-Path $specDir "spec.json"
            $specObj = @{
                title = "Self Test"
                subtitle = "Installer Check"
                unit = "Test Unit"
                date = "2026-12"
                style = 2
                slug = "selftest_deck"
                slides = @(@{ title = "1. Progress"; paras = @(@("Item A: ", "Body text for verification.")) })
            }
            [System.IO.File]::WriteAllText($specJson, ($specObj | ConvertTo-Json -Depth 6), (New-Object System.Text.UTF8Encoding($false)))
            & $PythonExe (Join-Path $destDir "scripts\build_plain_deck.py") $specJson (Join-Path $specDir "out")
            if ($LASTEXITCODE -ne 0 -or -not (Test-Path (Join-Path $specDir "out\selftest_deck.pptd"))) {
                Write-Host "Self-test build failed. Make sure PyYAML is installed: $PythonExe -m pip install pyyaml"
                exit 1
            }
            Write-Host "Self-test passed (template verify + PPTD build OK)."
        }
    }
    Write-Host "Installation finished. Restart Kimi desktop or open a NEW conversation to use plain-report-ppt."
} finally {
    if (Test-Path $tmpRoot) { Remove-Item $tmpRoot -Recurse -Force -ErrorAction SilentlyContinue }
}
