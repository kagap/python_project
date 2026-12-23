param([string]$Pbip, [string]$ShotPrefix, [string]$Pages, [int]$Wait = 45, [switch]$Keep)
# Opens one generated PBIP in its own Power BI Desktop, refreshes it, saves a picture of every page (names separated by commas) and closes only the Desktop it opened.
# Several copies can run at the same time. The pages are selected through UI Automation (no keystrokes, no mouse); the interface is expected in Polish.
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes, System.Drawing
Add-Type -ReferencedAssemblies System.Drawing @"
using System; using System.Runtime.InteropServices; using System.Drawing; using System.Drawing.Imaging;
public class Win {
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint flags);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  public static string Shot(IntPtr h, string path) {
    RECT r; GetWindowRect(h, out r); int w = r.R - r.L, ht = r.B - r.T;
    if (w < 400 || ht < 300) return "window too small";
    using (Bitmap b = new Bitmap(w, ht)) { using (Graphics g = Graphics.FromImage(b)) { IntPtr dc = g.GetHdc(); PrintWindow(h, dc, 2); g.ReleaseHdc(dc); } b.Save(path, ImageFormat.Png); }
    return "saved " + w + "x" + ht;
  }
}
"@
$A = [System.Windows.Automation.AutomationElement]; $D = [System.Windows.Automation.TreeScope]::Descendants
function Find-Name($root, $n, $type) {
    $c = New-Object System.Windows.Automation.PropertyCondition($A::NameProperty, $n)
    if ($type) { $c = New-Object System.Windows.Automation.AndCondition($c, (New-Object System.Windows.Automation.PropertyCondition($A::ControlTypeProperty, $type))) }
    $root.FindFirst($D, $c)
}
$name = [IO.Path]::GetFileNameWithoutExtension($Pbip)
Start-Process -FilePath $Pbip
$p = $null
for ($i = 0; $i -lt 60 -and -not $p; $i++) { Start-Sleep 2; $p = Get-Process PBIDesktop -EA SilentlyContinue | Where-Object { $_.MainWindowTitle -eq $name } | Select-Object -First 1 }
if (-not $p) { "${name}: window not found; open windows: " + ((Get-Process PBIDesktop -EA SilentlyContinue).MainWindowTitle -join ' | '); exit 1 }
Start-Sleep 12
[Win]::ShowWindow($p.MainWindowHandle, 3) | Out-Null
$refresh = "Od" + [char]0x15B + "wie" + [char]0x17C + " teraz"
$el = $null
for ($i = 0; $i -lt 30 -and -not $el; $i++) { $el = Find-Name ($A::FromHandle($p.MainWindowHandle)) $refresh $null; if (-not $el) { Start-Sleep 2 } }
if ($el) { $el.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke(); "${name}: refresh" } else { "${name}: no refresh banner" }
Start-Sleep $Wait
$tip = Find-Name ($A::FromHandle($p.MainWindowHandle)) "Rozumiem" $null     # the tip about new features covers the page
if ($tip) { try { $tip.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke() } catch {} }
foreach ($pg in $Pages.Split(',')) {
    $tab = Find-Name ($A::FromHandle($p.MainWindowHandle)) $pg ([System.Windows.Automation.ControlType]::TabItem)
    if ($tab) { $tab.GetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern).Select(); Start-Sleep 7 } else { "${name}: tab '$pg' not found" }
    $r = [Win]::Shot($p.MainWindowHandle, "${ShotPrefix}_$pg.png")
    if ($r -eq "window too small") { [Win]::ShowWindow($p.MainWindowHandle, 9) | Out-Null; [Win]::ShowWindow($p.MainWindowHandle, 3) | Out-Null; Start-Sleep 4; $r = [Win]::Shot($p.MainWindowHandle, "${ShotPrefix}_$pg.png") }
    "$name $pg $r"
}
if (-not $Keep) { Stop-Process -Id $p.Id -Force }
