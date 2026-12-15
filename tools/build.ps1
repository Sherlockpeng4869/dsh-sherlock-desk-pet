#requires -Version 5.1
<#
  Build SherlockPet.exe with the .NET Framework C# compiler that ships with Windows.
  No Node, .NET SDK or other package is required.
#>
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$fx = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319'
if (-not (Test-Path (Join-Path $fx 'csc.exe'))) {
    $fx = Join-Path $env:WINDIR 'Microsoft.NET\Framework\v4.0.30319'
}
$csc = Join-Path $fx 'csc.exe'
if (-not (Test-Path $csc)) { throw '找不到 .NET Framework 4.x 的 csc.exe' }

$outDir = Join-Path $root 'dist'
New-Item -ItemType Directory -Force -Path $outDir | Out-Null
$outExe = Join-Path $outDir 'SherlockPet.exe'

$refs = @(
    (Join-Path $fx 'WPF\PresentationFramework.dll'),
    (Join-Path $fx 'WPF\PresentationCore.dll'),
    (Join-Path $fx 'WPF\WindowsBase.dll'),
    (Join-Path $fx 'System.Xaml.dll'),
    (Join-Path $fx 'Microsoft.CSharp.dll'),
    (Join-Path $fx 'System.Core.dll'),
    (Join-Path $fx 'System.dll'),
    (Join-Path $fx 'System.Web.Extensions.dll')
)
$argsList = New-Object System.Collections.Generic.List[string]
$argsList.Add('/nologo')
$argsList.Add('/target:winexe')
$argsList.Add('/platform:anycpu')
$argsList.Add('/optimize+')
$argsList.Add('/codepage:65001')
$argsList.Add('/warn:4')
$argsList.Add("/out:$outExe")
$argsList.Add("/win32icon:$(Join-Path $root 'assets\sherlock.ico')")
$argsList.Add("/win32manifest:$(Join-Path $root 'src\app.manifest')")
foreach ($r in $refs) { $argsList.Add("/reference:$r") }
$helper = Join-Path $root 'src\balance_helper.py'
if (-not (Test-Path $helper)) { throw "缺少余额查询辅助脚本 $helper" }
$argsList.Add("/resource:${helper},balance_helper.py")
$poseKeys = @('idle','idle2','blink','talk','talk2','think','magnify','sleep','happy')
foreach ($i in 1..12) { $poseKeys += "walk$i" }
foreach ($key in $poseKeys) {
    $png = Join-Path $root "assets\raw\$key.png"
    if (-not (Test-Path $png)) { throw "缺少素材 $png （先运行 tools\build_art.py all）" }
    $argsList.Add("/resource:${png},pose_${key}.png")
}
foreach ($cs in Get-ChildItem (Join-Path $root 'src') -Filter *.cs | Sort-Object Name) {
    $argsList.Add($cs.FullName)
}

& $csc @argsList
if ($LASTEXITCODE -ne 0) { throw "csc 编译失败（exit $LASTEXITCODE）" }

# Keep the distribution folder clean of developer debug files, but preserve the
# user's settings.ini (position, scale, preferences, cached balance).
foreach ($staleName in 'debug.flag','debug.log','startup.log','petcmd.txt','error.log') {
    $stale = Join-Path $outDir $staleName
    if (Test-Path $stale) { Remove-Item $stale -Force }
}
$readme = Join-Path $root 'README.md'
if (Test-Path $readme) {
    # The dist copy sits next to the exe, so drop the leading dist/ in links.
    $readmeText = [System.IO.File]::ReadAllText($readme, [System.Text.Encoding]::UTF8)
    $readmeText = $readmeText.Replace('](dist/SherlockPet.exe)', '](SherlockPet.exe)').Replace('`dist/SherlockPet.exe`', '`SherlockPet.exe`')
    [System.IO.File]::WriteAllText((Join-Path $outDir 'README.md'), $readmeText, (New-Object System.Text.UTF8Encoding($false)))
}
$previewSrc = Join-Path $root 'preview'
$previewDst = Join-Path $outDir 'preview'
if (Test-Path $previewSrc) {
    if (Test-Path $previewDst) { Remove-Item $previewDst -Recurse -Force }
    Copy-Item $previewSrc $previewDst -Recurse -Force
}
Get-Item $outExe | Select-Object FullName, Length, LastWriteTime
