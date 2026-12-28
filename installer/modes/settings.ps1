param($w,$h,$fsr,$ao,$sh)
$p=Join-Path (Split-Path $PSScriptRoot) 'settings.ini'; $t=[IO.File]::ReadAllText($p)
$s=@{width=$w;height=$h;fsr=$fsr;ambient_occlusion=$ao;shadow_quality=$sh}
foreach($k in $s.Keys){ $t=[regex]::Replace($t,'(?m)^'+$k+' = [^\r\n]*',$k+' = '+$s[$k]) }
[IO.File]::WriteAllText($p,$t)
