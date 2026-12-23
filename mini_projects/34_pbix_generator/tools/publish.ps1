param([string]$Name, [string]$Pages = "", [string]$ShotPrefix = "", [string]$Workspace = "Portfolio", [int]$Wait = 16, [switch]$NoPublish)
# Opens a generated PBIP in its own Power BI Desktop, refreshes and saves it, takes pictures of the pages, publishes it to a workspace of the signed-in account and closes that Desktop.
# Everything goes through UI Automation (no keystrokes, no mouse); the interface is expected in Polish.
[Console]::OutputEncoding = [Text.Encoding]::UTF8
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

function Press($el) { if (-not $el) { return "missing" }; foreach ($pt in 'InvokePattern','SelectionItemPattern','ExpandCollapsePattern','TogglePattern') { try { $q = $el.GetCurrentPattern(([type]"System.Windows.Automation.$pt")::Pattern); switch ($pt) { 'InvokePattern' { $q.Invoke() } 'SelectionItemPattern' { $q.Select() } 'ExpandCollapsePattern' { $q.Expand() } 'TogglePattern' { $q.Toggle() } }; return "pressed ($pt)" } catch {} }; "no pattern" }
function Show-Tree($root, $types) { foreach ($e in $root.FindAll($D, [System.Windows.Automation.Condition]::TrueCondition)) { $t = $e.Current.ControlType.ProgrammaticName -replace 'ControlType.',''; if (($types -contains $t) -and $e.Current.Name) { "$t | $($e.Current.Name) | $($e.Current.AutomationId)" } } }
$Pbip = "C:\pbi_new\$Name\$Name.pbip"
$before = @((Get-Process PBIDesktop -EA SilentlyContinue).Id)
Start-Process -FilePath $Pbip
$p = $null
for ($i = 0; $i -lt 60 -and -not $p; $i++) { Start-Sleep 2; $p = Get-Process PBIDesktop -EA SilentlyContinue | Where-Object { $_.MainWindowTitle -eq $name -and $before -notcontains $_.Id } | Select-Object -First 1 }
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

$r = $A::FromHandle($p.MainWindowHandle)
"save: " + (Press (Find-Name $r "Zapisz" ([System.Windows.Automation.ControlType]::Button)))
for ($i = 0; $i -lt 20; $i++) { Start-Sleep 2; $c = Get-ChildItem (Split-Path $Pbip) -Recurse -Force -Filter cache.abf -EA SilentlyContinue; if ($c) { break } }
"cache: " + $(if ($c) { [math]::Round((Get-Item $c.FullName -Force).Length / 1MB, 1) } else { "none" }) + " MB"
if ($Pages) { foreach ($pg in $Pages.Split(',')) {
    $tab = Find-Name $r $pg ([System.Windows.Automation.ControlType]::TabItem)
    if ($tab) { Press $tab | Out-Null; Start-Sleep 7 } else { "${Name}: tab '$pg' not found" }
    "$Name $pg " + [Win]::Shot($p.MainWindowHandle, "${ShotPrefix}_$pg.png")
}
Press (Find-Name $r $Pages.Split(',')[0] ([System.Windows.Automation.ControlType]::TabItem)) | Out-Null; Start-Sleep 2 }
if (-not $NoPublish) {
    "publish: " + (Press ($r.FindFirst($D, (New-Object System.Windows.Automation.PropertyCondition($A::AutomationIdProperty, "publish")))))
    $li = $null
    for ($i = 0; $i -lt 15 -and -not $li; $i++) { Start-Sleep 2; $li = Find-Name $r $Workspace ([System.Windows.Automation.ControlType]::ListItem) }
    "workspace: " + (Press $li); Start-Sleep 2
    $ok = $false; try { $ok = $li.GetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern).Current.IsSelected } catch {}
    if (-not $ok) { "${Name}: workspace not selected, NOT published"; Stop-Process -Id $p.Id -Force; exit 1 }
    "choose: " + (Press (Find-Name $r "Wybierz" ([System.Windows.Automation.ControlType]::Button)))
    $done = ""
    for ($i = 0; $i -lt 40 -and -not $done; $i++) {
        Start-Sleep 3
        # "Replace this dataset?": the report was published before; press the button of that dialog only (the ribbon has buttons with the same name)
        foreach ($e in $r.FindAll($D, (New-Object System.Windows.Automation.PropertyCondition($A::AutomationIdProperty, "okButton")))) { if ($e.Current.Name -eq ("Zamie" + [char]0x144)) { "replace: " + (Press $e); Start-Sleep 3; break } }
        foreach ($e in $r.FindAll($D, (New-Object System.Windows.Automation.PropertyCondition($A::ControlTypeProperty, [System.Windows.Automation.ControlType]::Text)))) { if ($e.Current.Name -match 'Powodzenie|powodzeniem|Sukces|Nie mo.na opublikowa|ju. istnieje|Zast.pi|Wyst.pi') { $done = $e.Current.Name; break } }
        if (-not $done) { foreach ($e in $r.FindAll($D, (New-Object System.Windows.Automation.PropertyCondition($A::ControlTypeProperty, [System.Windows.Automation.ControlType]::Hyperlink)))) { if ($e.Current.Name -match 'Power BI') { $done = "link: " + $e.Current.Name; break } } }
    }
    "${Name}: result: $done"
    [Win]::Shot($p.MainWindowHandle, "${ShotPrefix}_published.png") | Out-Null
}
Stop-Process -Id $p.Id -Force
