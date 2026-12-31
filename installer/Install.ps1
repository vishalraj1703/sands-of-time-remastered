# Makes a separate, modded copy of Prince of Persia: The Sands of Time. Your own game is only read, never changed.
param([string]$Game='', [string]$Target='', [switch]$Quiet, [switch]$NoDownload, [switch]$ByHand)
$ErrorActionPreference='Stop'; $ProgressPreference='Continue'
$here=$PSScriptRoot; $root=Split-Path $here; $dl=Join-Path $root 'PUT DOWNLOADS HERE'
$ORIG='733c12c4896231b28302f9d257aa92bca033760b0d80679d6876d0fa580628c2'
$DONE='8ee6ab5a0497f4c2f3e4d93d6c3911f68d099608478dc5d3db756177c1000438'
$BF=3999012864; $TOTAL=4054978884
$JADESUM='ac01ac7a0dcd1ba21e7ea7f6d10f65398a88db5c80cfeb2ce245a149e6602b59'
$MOD='https://github.com/vishalraj1703/sands-of-time-remastered/releases/download/v1.1/'
$SHADESUM='383354d97bab8378bcc132e2e214010f7220f45021903108754bc4dac01b8eca'
$LOG=Join-Path $root 'install-log.txt'
# what happened, for asking for help. The name of your Windows user is left out
function Note($m){ try { Add-Content -LiteralPath $LOG -Value ((Get-Date -Format 'HH:mm:ss ')+([string]$m).Replace($env:USERPROFILE,'~')) -Encoding UTF8 } catch {} }
function Stop-Here($m){ Note "STOPPED: $m"; Write-Host ''; Write-Host $m -ForegroundColor Red; Write-Host "`nNOT FINISHED. The reason is also saved in install-log.txt, next to Install.bat." -ForegroundColor Yellow; exit 1 }
function Step($m){ Note $m; Write-Host ''; Write-Host $m -ForegroundColor Cyan }
function Sha($f,$what){ $h=[RebornPatch]::Sha($f,[Action[int]]{ param($p) Write-Progress -Activity $what -PercentComplete $p }); Write-Progress -Activity $what -Completed; $h }
# gets one file from its official page into 'PUT DOWNLOADS HERE'. A stopped download goes on where it was
function Get-File($name,$url){
  $part=Join-Path $dl "$name.part"; Write-Host "Downloading $name"
  for($i=1;$i -le 5;$i++){ & "$env:SystemRoot\System32\curl.exe" --location --fail --continue-at - --progress-bar --output $part $url; if($LASTEXITCODE -in 0,22){ break }; if($i -lt 5){ Write-Host 'The connection stopped. I try again ...'; Start-Sleep 5 } }
  if($LASTEXITCODE -eq 22){ Write-Host "$name is not open to download from here. Get it in your browser (see the README) and put it in the folder 'PUT DOWNLOADS HERE'." -ForegroundColor Yellow; return }
  if($LASTEXITCODE -ne 0){ Write-Host "Could not download $name." -ForegroundColor Yellow; return }
  Move-Item -LiteralPath $part -Destination (Join-Path $dl $name) -Force
}
function Find-Game {
  $s=@(); foreach($k in 'HKCU:\Software\Valve\Steam','HKLM:\SOFTWARE\WOW6432Node\Valve\Steam'){ $r=Get-ItemProperty $k -ErrorAction SilentlyContinue; if($r.SteamPath){$s+=$r.SteamPath}; if($r.InstallPath){$s+=$r.InstallPath} }
  foreach($p in @($s)){ $v=Join-Path $p 'steamapps\libraryfolders.vdf'; if(Test-Path -LiteralPath $v){ foreach($m in [regex]::Matches([IO.File]::ReadAllText($v),'"path"\s+"([^"]+)"')){ $s+=$m.Groups[1].Value.Replace('\\','\') } } }
  $all=@(foreach($p in $s){ Join-Path $p 'steamapps\common\Prince of Persia The Sands of Time' })
  # not only Steam: what Windows lists as installed, and the usual folders of other shops and discs
  foreach($k in 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*','HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*','HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*'){ $all+=@(Get-ItemProperty $k -ErrorAction SilentlyContinue | Where-Object { $_.DisplayName -like '*Sands of Time*' -and $_.InstallLocation } | ForEach-Object { $_.InstallLocation.Trim('"') }) }
  foreach($d in Get-PSDrive -PSProvider FileSystem){ foreach($f in 'Program Files (x86)\Ubisoft\Prince of Persia The Sands of Time','Program Files (x86)\Ubisoft\Ubisoft Game Launcher\games\Prince of Persia The Sands of Time','GOG Games\Prince of Persia The Sands of Time','Games\Prince of Persia The Sands of Time','Prince of Persia The Sands of Time'){ $all+=Join-Path $d.Root $f } }
  foreach($g in $all){ if($g -and (Test-Path -LiteralPath (Join-Path $g 'prince.bf') -ErrorAction SilentlyContinue)){ return [IO.Path]::GetFullPath($g) } }
}
# the ReShade setup is a program with a zip behind it: find where the zip starts
function Open-SetupZip($f){
  $b=[IO.File]::ReadAllBytes($f); $i=$b.Length-22; while($i -ge 0 -and [BitConverter]::ToUInt32($b,$i) -ne 0x06054b50){ $i-- }
  if($i -lt 0){ throw 'no zip inside' }
  $start=$i-[BitConverter]::ToUInt32($b,$i+12)-[BitConverter]::ToUInt32($b,$i+16); if($start -lt 0){ throw 'no zip inside' }
  $m=New-Object IO.MemoryStream(,$b[$start..($b.Length-1)]); return New-Object IO.Compression.ZipArchive($m)
}
$made=$null
try { Set-Content -LiteralPath $LOG -Value 'Sands of Time Remastered - installer log' -Encoding UTF8 } catch {}
try {
  Write-Host 'SANDS OF TIME REMASTERED - free fan mod, not made or supported by Ubisoft'
  if(-not [Environment]::Is64BitProcess){ Stop-Here 'This needs 64-bit Windows 10 or 11.' }
  $cp=New-Object System.CodeDom.Compiler.CompilerParameters; $cp.CompilerOptions='/unsafe /optimize'; [void]$cp.ReferencedAssemblies.Add('System.dll'); [void]$cp.ReferencedAssemblies.Add('System.Core.dll')
  Add-Type -TypeDefinition ([IO.File]::ReadAllText((Join-Path $here 'Patch.cs'))) -CompilerParameters $cp
  Add-Type -AssemblyName System.IO.Compression; Add-Type -AssemblyName System.IO.Compression.FileSystem

  Step '1/5  Looking for the files'
  if(-not $Game){ $Game=Find-Game }
  if(-not $Game -and -not $Quiet){ Write-Host 'I could not find the game by myself.'; $Game=(Read-Host 'Paste the folder of the game here (the one with prince.bf)').Trim('" ') }
  if(-not $Game -or -not (Test-Path -LiteralPath (Join-Path $Game 'prince.bf'))){ Stop-Here 'The game was not found. You need your own copy of Prince of Persia: The Sands of Time, installed.' }
  Write-Host "Game:     $Game"
  $want=@(Get-Content -LiteralPath (Join-Path $here 'checksums.txt') | Where-Object { $_ } | ForEach-Object { ,($_ -split '\s+') })
  $miss=@(); foreach($w in $want){ if(-not (Test-Path -LiteralPath (Join-Path $dl $w[1]))){ $miss+=,@($w[1],($MOD+$w[1]),'this mod, on GitHub') } }
  if(-not (Get-ChildItem -LiteralPath $dl -Filter 'openjade*.zip')){ $miss+=,@('openjade-windows-x64.zip','https://github.com/dekamaru/openjade/releases/download/1.1.1/openjade-windows-x64.zip','openjade 1.1.1 by dekamaru, 28 MB') }
  if(-not (Get-ChildItem -LiteralPath $dl -Filter 'ReShade_Setup*.exe')){ $miss+=,@('ReShade_Setup_6.9.1.exe','https://reshade.me/downloads/ReShade_Setup_6.9.1.exe','ReShade by crosire, 4 MB, for the richer colours') }
  if($miss.Count -and -not $NoDownload -and -not $Quiet){
    Write-Host ''; Write-Host 'These files are still missing:'; foreach($m in $miss){ Write-Host "  - $($m[0])   ($($m[2]))" }
    if((Read-Host 'Shall I download them now from their official pages? (y/n)') -match '^\s*(y|yes)\s*$'){ foreach($m in $miss){ Get-File $m[0] $m[1] } }
  }
  $jade=Get-ChildItem -LiteralPath $dl -Filter 'openjade*.zip' | Select-Object -First 1
  if($jade -and (Sha $jade.FullName 'Checking openjade') -ne $JADESUM){
    Note "openjade zip is not the tested file: $($jade.Name), $($jade.Length) bytes"
    if($NoDownload -or $Quiet){ Stop-Here "Your openjade file is damaged, or not version 1.1.1. Download openjade-windows-x64.zip again (the link is in the README)." }
    Write-Host 'Your openjade file is damaged, or not version 1.1.1. I download it again.' -ForegroundColor Yellow
    Move-Item -LiteralPath $jade.FullName -Destination ($jade.FullName+'.old') -Force
    Get-File 'openjade-windows-x64.zip' 'https://github.com/dekamaru/openjade/releases/download/1.1.1/openjade-windows-x64.zip'
    $jade=Get-ChildItem -LiteralPath $dl -Filter 'openjade*.zip' | Select-Object -First 1
    if($jade -and (Sha $jade.FullName 'Checking openjade') -ne $JADESUM){ Stop-Here 'The openjade download was damaged again. Please try once more, or download it in your browser (the link is in the README).' }
  }
  if(-not $jade){ Stop-Here "openjade is missing. Download openjade-windows-x64.zip (version 1.1.1) and put it in the folder 'PUT DOWNLOADS HERE'. The link is in the README." }
  $parts=@(Get-ChildItem -LiteralPath $dl -Filter 'remastered.0*' | Sort-Object Name)
  foreach($w in $want){ if($parts.Name -notcontains $w[1]){ Stop-Here "$($w[1]) is missing. Put all patch files (remastered.001, remastered.002 ...) in the folder 'PUT DOWNLOADS HERE'." } }
  $parts=@($parts | Where-Object { $want.ForEach({$_[1]}) -contains $_.Name })
  $shade=Get-ChildItem -LiteralPath $dl -Filter 'ReShade_Setup*.exe' | Select-Object -First 1
  if($shade -and $shade.Name -eq 'ReShade_Setup_6.9.1.exe' -and (Sha $shade.FullName 'Checking ReShade') -ne $SHADESUM){ Write-Host 'Your ReShade file is damaged or changed, so I do not use it.' -ForegroundColor Yellow; $shade=$null }
  if($shade){ Write-Host "ReShade:  $($shade.Name)" } else { Write-Host 'ReShade:  not found. The mod still works, only without the 30% richer colours.' -ForegroundColor Yellow }
  if(-not $Target){ $Target=Join-Path $root 'Sands of Time Remastered' }
  $Target=[IO.Path]::GetFullPath($Target)
  if(($Target.TrimEnd('\')+'\').StartsWith($Game.TrimEnd('\')+'\',[StringComparison]::OrdinalIgnoreCase)){ Stop-Here 'Please unpack this installer somewhere outside the game folder.' }
  if(-not $Quiet -and (Test-Path -LiteralPath (Join-Path $Target 'POP.EXE')) -and -not (Test-Path -LiteralPath (Join-Path $Target 'Play Next Gen.bat'))){
    Write-Host "There is an unfinished copy from an earlier try: $Target" -ForegroundColor Yellow
    if((Read-Host 'Shall I delete this unfinished copy and start fresh? Your own game stays. (y/n)') -match '^\s*(y|yes)\s*$'){ Remove-Item -LiteralPath $Target -Recurse -Force }
  }
  if((Test-Path -LiteralPath $Target) -and @(Get-ChildItem -LiteralPath $Target -Force).Count){ Stop-Here "This folder already has something in it: $Target`nMove or delete it first, then start again. (Your saved games are in its Profiles folder.)" }
  $size=(Get-ChildItem -LiteralPath $Game -Recurse -File | Measure-Object Length -Sum).Sum; $need=$size+$TOTAL+200MB
  $free=(New-Object IO.DriveInfo ([IO.Path]::GetPathRoot($Target))).AvailableFreeSpace
  if($free -lt $need){ Stop-Here ('Not enough free space: {0:n1} GB needed, {1:n1} GB free.' -f ($need/1GB),($free/1GB)) }

  Step '2/5  Checking your game and the downloads'
  if((Sha (Join-Path $Game 'prince.bf') 'Checking your game') -ne $ORIG){ Stop-Here "Your prince.bf is not the file this mod was made for (another mod, or another version of the game).`nRemove other mods, or repair the game in the app you got it from. (Steam: right-click the game > Properties > Installed Files > Verify integrity.)" }
  foreach($w in $want){ $f=($parts | Where-Object Name -eq $w[1]).FullName; if((Sha $f "Checking $($w[1])") -ne $w[0]){ Stop-Here "$($w[1]) is damaged. Please download it again." } }
  Write-Host 'All good.'

  Step '3/5  Copying your game to the new folder'
  $made=$Target; [void][IO.Directory]::CreateDirectory($Target)
  $src=$Game.TrimEnd('\')
  foreach($f in Get-ChildItem -LiteralPath $src -Recurse -File){ $rel=$f.FullName.Substring($src.Length+1); if($rel -eq 'prince.bf'){continue}; $to=Join-Path $Target $rel; [void][IO.Directory]::CreateDirectory((Split-Path $to)); [IO.File]::Copy($f.FullName,$to,$true); [IO.File]::SetAttributes($to,'Normal') }
  Note 'game files copied'
  if(-not $ByHand){
  $z=[IO.Compression.ZipFile]::OpenRead($jade.FullName)
  try { foreach($e in $z.Entries){ if(-not $e.Name){continue}; Note "unpacking $($e.FullName)"; $to=[IO.Path]::GetFullPath((Join-Path $Target $e.FullName)); if(-not $to.StartsWith($Target.TrimEnd('\')+'\')){ throw 'Strange path in the openjade zip.' }; [void][IO.Directory]::CreateDirectory((Split-Path $to)); [IO.Compression.ZipFileExtensions]::ExtractToFile($e,$to,$true) } } finally { $z.Dispose() }
  if(-not (Test-Path -LiteralPath (Join-Path $Target 'openjade.exe'))){ throw 'openjade.exe is missing after unpacking. Your antivirus may have moved it away: look in its history.' }
  Note 'openjade unpacked'
  }

  Step '4/5  Building the new game file (this is the long part)'
  $o=Join-Path $Target 'outfits'; [void][IO.Directory]::CreateDirectory($o)
  $bins=[string[]]@('Blue','Black','Green','Purple','Red' | ForEach-Object { Join-Path $o "$_.bin" }); $new=Join-Path $Target 'prince.bf'
  [RebornPatch]::Build((Join-Path $src 'prince.bf'),[string[]]$parts.FullName,$new,$TOTAL,$BF,$bins,[Action[int]]{ param($p) Write-Progress -Activity 'Building the new game file' -PercentComplete $p })
  Write-Progress -Activity 'Building the new game file' -Completed
  if((Sha $new 'Checking the new game file') -ne $DONE){ throw 'The new game file did not come out right. Please try again.' }

  Step '5/5  Settings and Play buttons'
  Copy-Item -LiteralPath (Join-Path $here 'wear.ps1') -Destination $o
  Copy-Item -LiteralPath (Join-Path $here 'modes') -Destination $Target -Recurse
  Copy-Item -LiteralPath (Join-Path $here 'settings.ini') -Destination $Target
  foreach($f in Get-ChildItem -LiteralPath (Join-Path $here 'play') -File){ Copy-Item -LiteralPath $f.FullName -Destination $Target }
  if($shade){
    $r=Join-Path $Target 'reshade'; [void][IO.Directory]::CreateDirectory($r); $z=$null
    try { $z=Open-SetupZip $shade.FullName; foreach($n in 'ReShade64.dll','ReShade64.json'){ [IO.Compression.ZipFileExtensions]::ExtractToFile($z.GetEntry($n),(Join-Path $r $n),$true) } ; Copy-Item -LiteralPath (Join-Path $here 'shaders') -Destination (Join-Path $r 'Shaders') -Recurse; Copy-Item -LiteralPath (Join-Path $here 'ReShade.ini') -Destination $Target }
    catch { Remove-Item -LiteralPath $r -Recurse -Force; Write-Host 'Could not read this ReShade file, so the richer colours are left out.' -ForegroundColor Yellow }
    finally { if($z){ $z.Dispose() } }
  }
  $made=$null
  if($ByHand){
    # the player unpacks openjade the normal Windows way, so the antivirus sees the whole file and decides
    $z=[IO.Compression.ZipFile]::OpenRead($jade.FullName); $s=$z.GetEntry('openjade.exe').Open(); $h=[Security.Cryptography.SHA256]::Create(); $good=[BitConverter]::ToString($h.ComputeHash($s)); $s.Dispose(); $z.Dispose()
    Note 'waiting for openjade'
    Write-Host ''; Write-Host 'ONE LAST STEP, by you: unpack openjade' -ForegroundColor Cyan
    Write-Host "  1. Open the folder 'PUT DOWNLOADS HERE'"
    Write-Host "  2. Right-click $($jade.Name) > Extract All"
    Write-Host '  3. Clear the box, then type or paste this folder:'
    Write-Host "     $Target" -ForegroundColor Green
    Write-Host '  4. Click Extract. If Windows asks, choose Replace'
    $exe=Join-Path $Target 'openjade.exe'
    while($true){
      [void](Read-Host "`nPress Enter here when it is unpacked (or close this window to stop)")
      if(-not (Test-Path -LiteralPath $exe)){ $sub=Get-ChildItem -LiteralPath $Target -Recurse -Filter openjade.exe -File | Select-Object -First 1; Note "openjade.exe not found, in a subfolder: $([bool]$sub)"
        if($sub){ Write-Host "It is one folder too deep: $($sub.DirectoryName)`nMove everything in that folder to $Target" -ForegroundColor Yellow }
        else { Write-Host "openjade.exe is not in $Target yet. If it was there and vanished, your antivirus took it away: look in its history. Do not switch the antivirus off." -ForegroundColor Yellow }
        continue }
      try { $s=[IO.File]::OpenRead($exe); $now=[BitConverter]::ToString($h.ComputeHash($s)); $s.Dispose() } catch { $now=''; Note "cannot read openjade.exe: $($_.Exception.Message)" }
      if($now -eq $good -and (Test-Path -LiteralPath (Join-Path $Target 'avcodec-63.dll'))){ break }
      Write-Host 'openjade is not completely unpacked yet, or something blocks it. Please unpack it again.' -ForegroundColor Yellow
    }
  }
  Note 'DONE'
  Write-Host ''; Write-Host 'DONE! Open this folder and double-click "Play Next Gen":' -ForegroundColor Green; Write-Host "  $Target"
  if(-not $Quiet){ Start-Process explorer.exe "`"$Target`"" }
  exit 0
} catch {
  $x=$_.Exception; while($x.InnerException){ $x=$x.InnerException }
  Note ("ERROR {0} 0x{1:X8} line {2}: {3}" -f $x.GetType().Name,$x.HResult,$_.InvocationInfo.ScriptLineNumber,$x.Message)
  $why=$x.Message; if($x.HResult -in -2147024671,-2147024670){ $why="Your antivirus blocked a file: $why`nLook in Windows Security > Virus & threat protection > Protection history to see which file it was." }
  if($made){ Write-Host 'Cleaning up the unfinished copy ...'; Remove-Item -LiteralPath $made -Recurse -Force -ErrorAction SilentlyContinue }
  Stop-Here ("Something went wrong: "+$why+"`nYour original game was not changed.")
}
