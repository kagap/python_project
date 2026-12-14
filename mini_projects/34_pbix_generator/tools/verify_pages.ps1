param([string]$Pbip, [string]$ShotPrefix, [string[]]$Pages)
# Opens a generated PBIP in Power BI Desktop (a Polish interface), refreshes it and screenshots the Desktop window for each report page.
# The pages are selected through UI Automation (no keystrokes, no mouse). Desktop is closed first, so do not use it while work of your own is open there.
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
$RefreshBtn = "Od" + [char]0x15B + "wie" + [char]0x17C   # the PowerShell file is read as ANSI, so the Polish letters are spelled as code points
$RefreshNow = $RefreshBtn + " teraz"
Add-Type @"
using System; using System.Runtime.InteropServices;
public class FGV { [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h); [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c); }
"@
$name = [IO.Path]::GetFileNameWithoutExtension($Pbip)
Get-Process PBIDesktop -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 3
Start-Process -FilePath $Pbip
$p = $null
for ($i = 0; $i -lt 40; $i++) {
    Start-Sleep -Seconds 3
    $p = Get-Process PBIDesktop -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle -eq $name } | Select-Object -First 1
    if ($p) { break }
}
if (-not $p) { "${name}: window not found"; exit 1 }
Start-Sleep -Seconds 15
[FGV]::ShowWindow($p.MainWindowHandle, 3) | Out-Null
[FGV]::SetForegroundWindow($p.MainWindowHandle) | Out-Null
Start-Sleep -Seconds 5
$el = $null
for ($i = 0; $i -lt 40; $i++) {
    $p = Get-Process PBIDesktop -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle -eq $name } | Select-Object -First 1
    $root = [System.Windows.Automation.AutomationElement]::FromHandle($p.MainWindowHandle)
    $el = $root.FindFirst([System.Windows.Automation.TreeScope]::Descendants, (New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::NameProperty, $RefreshNow)))
    if ($el) { break }
    Start-Sleep -Seconds 2
}
if ($el) { $el.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke(); "${name}: refresh invoked" } else { "${name}: no refresh banner" }
Start-Sleep -Seconds 60
foreach ($pg in $Pages) {
    $p = Get-Process PBIDesktop -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle -eq $name } | Select-Object -First 1
    $root = [System.Windows.Automation.AutomationElement]::FromHandle($p.MainWindowHandle)
    $cond = New-Object System.Windows.Automation.AndCondition((New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::NameProperty, $pg)), (New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ControlTypeProperty, [System.Windows.Automation.ControlType]::TabItem)))
    $tab = $root.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $cond)
    if ($tab) { $tab.GetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern).Select(); Start-Sleep -Seconds 8 } else { "${name}: tab '$pg' not found" }
    & "$PSScriptRoot\shot.ps1" -Out "${ShotPrefix}_$pg.png"
}
