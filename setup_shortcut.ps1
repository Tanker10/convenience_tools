# Create Desktop Shortcut for Qwen3-ASR Transcriber
$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut("$HOME\Desktop\Qwen3-ASR.lnk")

$CurrentDir = Get-Location
$Shortcut.TargetPath = "$CurrentDir\run.bat"
$Shortcut.WorkingDirectory = "$CurrentDir"

$IconPath = "$CurrentDir\assets\icon.ico"
if (Test-Path $IconPath) {
    $Shortcut.IconLocation = $IconPath
} else {
    $IconPath = "$CurrentDir\assets\icon.png"
    if (Test-Path $IconPath) { $Shortcut.IconLocation = $IconPath }
}

$Shortcut.Save()

Write-Host "---" -ForegroundColor Green
Write-Host "Desktop shortcut created successfully!" -ForegroundColor Green
Write-Host "If you don't see your icon yet, ensure assets/icon.ico exists." -ForegroundColor Cyan
Write-Host "---"
