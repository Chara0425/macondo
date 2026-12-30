# Puts Macondo Launcher into a .minecraft folder as a version of its own. No other version is touched.
# It needs a Minecraft Java 1.21.11 that is already there: the game itself is not in this package.
param([string]$Folder)
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'; [Net.ServicePointManager]::SecurityProtocol = 'Tls12'
$zh = "$((Get-Culture).Name) $([Globalization.CultureInfo]::InstalledUICulture.Name)" -match 'zh'; $here = Split-Path $PSScriptRoot; $name = 'Macondo Launcher'
function Say($c, $e, $colour = 'Gray') { Write-Host ('  ' + $(if ($zh) { $c } else { $e })) -ForegroundColor $colour }
function There($p) { Test-Path -LiteralPath $p }
function Read-Json($p) { [IO.File]::ReadAllText($p) | ConvertFrom-Json }
function Write-Text($p, $t) { [IO.File]::WriteAllText($p, $t, (New-Object Text.UTF8Encoding $false)) }
function Copy-Into($from, $to) { [void][IO.Directory]::CreateDirectory($to); foreach ($x in Get-ChildItem -LiteralPath $from) { Copy-Item -LiteralPath $x.FullName $to -Recurse -Force } }

# A 1.21.11 to build on: the plain one if there is one, else any other that carries the whole description of the game
function Find-Game($root) {
    $other = $null
    foreach ($d in Get-ChildItem -LiteralPath "$root\versions" -Directory) {
        $j = "$($d.FullName)\$($d.Name).json"; if ($d.Name -eq $name -or -not (There $j)) { continue }
        try { $v = Read-Json $j } catch { continue }
        if (-not $v.assetIndex -or $v.inheritsFrom -or "$($v.libraries.name)" -match 'neoforge|minecraftforge|quilt') { continue }
        if ($v.id -eq '1.21.11' -and $d.Name -eq '1.21.11' -and $v.mainClass -eq 'net.minecraft.client.main.Main' -and "$($v.libraries.name)" -notmatch 'optifine|fabric') { return @{ id = '1.21.11'; plain = $true } }
        $game = @($v.patches | Where-Object { $_.id -eq 'game' } | ForEach-Object { $_.version })
        if ((There "$($d.FullName)\$($d.Name).jar") -and ($v.clientVersion -eq '1.21.11' -or $v.id -like '1.21.11*' -or $game -contains '1.21.11')) { $other = @{ id = $d.Name; plain = $false } }
    }
    $other
}

function Install {
    # ---- which .minecraft
    if (-not $Folder) {
        $all = @("$env:APPDATA\.minecraft") + @(Get-Process | Where-Object { $_.ProcessName -match 'Plain Craft Launcher|^PCL|HMCL' -and $_.Path } | ForEach-Object { "$(Split-Path $_.Path)\.minecraft" }) | Select-Object -Unique | Where-Object { There "$_\versions" }
        $all = @($all | Where-Object { Find-Game $_ })
        if ($all.Count) {
            Say '装到哪个游戏文件夹？' 'Which game folder?'; for ($i = 0; $i -lt $all.Count; $i++) { Write-Host "    $($i + 1)  $($all[$i])" }; Say '  0  自己选一个文件夹' '  0  choose another one'; Write-Host ''
            $n = Read-Host $(if ($zh) { '  输入数字，直接回车就是 1' } else { '  Number (Enter = 1)' }); if ($n -eq '') { $n = '1' }; if ($n -match '^[1-9]$' -and [int]$n -le $all.Count) { $Folder = $all[[int]$n - 1] }
        }
        if (-not $Folder) {
            Say '请选你的 .minecraft 文件夹。用 PCL 或 HMCL 的话，它一般在启动器程序旁边。' 'Choose your .minecraft folder.'; Add-Type -AssemblyName System.Windows.Forms; $w = New-Object Windows.Forms.FolderBrowserDialog; $w.Description = '.minecraft'
            if ($w.ShowDialog() -ne 'OK') { Say '没有选，什么都没装。' 'Nothing chosen, nothing installed.'; return }; $Folder = $w.SelectedPath; if ((Split-Path $Folder -Leaf) -eq 'versions') { $Folder = Split-Path $Folder }
        }
    }
    $game = if (There "$Folder\versions") { Find-Game $Folder }
    if (-not $game) { Say '这个文件夹里没有能用的 Minecraft 1.21.11。先用你的启动器装好 1.21.11（原版，或者带 Fabric、OptiFine 的），启动一次，再来双击安装。' 'There is no Minecraft 1.21.11 to build on in this folder (plain, or with Fabric or OptiFine). Install it with your launcher, start it once, then run this again.' 'Red'; return }

    # ---- the version
    $to = "$Folder\versions\$name"; $first = -not (There "$to\options.txt"); $fabric = Read-Json "$PSScriptRoot\fabric.json"; [void][IO.Directory]::CreateDirectory("$to\mods"); [void][IO.Directory]::CreateDirectory("$to\PCL")
    Get-ChildItem -LiteralPath "$to\mods" | Where-Object { $_.Name -match '^macondo(-launcher)?-\d[\d.]*\.jar$' } | ForEach-Object { Remove-Item -LiteralPath $_.FullName }          # an earlier edition of the two
    if ($game.plain) { $fabric.id = $name; $v = $fabric }
    else {
        $from = "$Folder\versions\$($game.id)\$($game.id)"; $v = Read-Json "$from.json"; $v.id = $name; $v.mainClass = $fabric.mainClass; Copy-Item -LiteralPath "$from.jar" "$to\$name.jar" -Force; $v.PSObject.Properties.Remove('patches')
        $v.libraries = @($fabric.libraries) + @($v.libraries | Where-Object { $_.name -notmatch '^(optifine|net\.fabricmc|org\.ow2\.asm)' })
        $a = @(); $skip = $false; foreach ($x in $v.arguments.game) { if ($skip) { $skip = $false } elseif ($x -eq '--tweakClass') { $skip = $true } else { $a += $x } }; $v.arguments.game = $a
    }
    Write-Text "$to\$name.json" ($v | ConvertTo-Json -Depth 30)
    Copy-Into "$PSScriptRoot\libraries" "$Folder\libraries"
    foreach ($d in 'mods', 'resourcepacks', 'shaderpacks') { Copy-Into "$here\game\$d" "$to\$d" }
    if ($first) {                                                                          # somebody who has played keeps his own settings
        Copy-Into "$here\game\config" "$to\config"; Copy-Item -LiteralPath "$here\game\options.txt" $to
        if (-not (There "$to\PCL\Setup.ini")) { Write-Text "$to\PCL\Setup.ini" "VersionArgumentIndieV2:True`r`n" }                    # PCL: its own mods and saves
        if (-not (There "$to\hmclversion.cfg")) { Write-Text "$to\hmclversion.cfg" '{"usesGlobal": false, "gameDirType": 1}' }          # HMCL: the same
    }
    Get-ChildItem -LiteralPath $here -Filter '*README.txt' | ForEach-Object { Copy-Item -LiteralPath $_.FullName $to -Force }; Get-ChildItem -LiteralPath $here -Directory | Where-Object { $_.Name -notin 'game', 'setup' } | ForEach-Object { Copy-Into $_.FullName "$to\$($_.Name)" }
    foreach ($m in Get-ChildItem -LiteralPath "$here\game\mods") { if (-not (There "$to\mods\$($m.Name)")) { throw "$($m.Name) ?" } }
    Say "版本装好了：$to" "Version installed: $to" 'Green'

    # ---- the resource pack comes from its author; one that is already there is left alone
    $p = Read-Json "$PSScriptRoot\jicklus.json"; $f = "$to\resourcepacks\JICKLUS.zip"
    if (-not (There $f)) {
        Say '正在从作者的页面下载材质包 JICKLUS……' 'Fetching the resource pack JICKLUS from its author''s page ...'
        try { (New-Object Net.WebClient).DownloadFile($p.url, "$f.part"); if ((Get-FileHash -LiteralPath "$f.part" -Algorithm SHA512).Hash -ne $p.sha512) { throw 'different file' }; Move-Item -LiteralPath "$f.part" $f; Say 'JICKLUS 装好了。' 'JICKLUS installed.' 'Green' }
        catch { if (There "$f.part") { Remove-Item -LiteralPath "$f.part" }; Say "JICKLUS 没下下来，不影响玩，方块会是原版的样子。想要的话自己下，放进 $to\resourcepacks ，文件名保持 JICKLUS.zip：" "JICKLUS could not be fetched. The game works without it. To add it, put JICKLUS.zip into $to\resourcepacks :" 'Yellow'; Write-Host '    https://modrinth.com/resourcepack/jicklus' }
    }

    # ---- Minecraft's own launcher shows only what stands in its list
    if ($game.plain) {
        foreach ($l in "$Folder\launcher_profiles.json", "$Folder\launcher_profiles_microsoft_store.json") {
            if (-not (There $l)) { continue }; $q = Read-Json $l; if (-not $q.profiles) { continue }
            $now = (Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ss.fffZ'); $q.profiles | Add-Member -Force -NotePropertyName 'macondo-launcher' -NotePropertyValue ([pscustomobject]@{ created = $now; lastUsed = $now; name = $name; type = 'custom'; icon = 'Grass'; lastVersionId = $name; gameDir = $to; javaArgs = '-Xmx4G' }); Write-Text $l ($q | ConvertTo-Json -Depth 30)
        }
    }
    Write-Host ''; Say '好了。打开启动器，选 Macondo Launcher，启动，点 Go to Macondo。' 'Done. Open your launcher, choose Macondo Launcher, start, and click Go to Macondo.' 'Green'
    Say '一开始是英文，点左下的地球图标换成简体中文。看不到这个版本就刷新一下，或者重开启动器。' 'If the version is not listed, close the launcher and open it again.'
    Say '用 HMCL 的话，标题画面要是没有“Go to Macondo”，就去这个版本的设置里打开“版本隔离”。' 'HMCL: if there is no "Go to Macondo" on the title screen, switch on the isolation of this version in its settings.'
}

Write-Host ''; Say 'Macondo Launcher 1.0.0 安装' 'Macondo Launcher 1.0.0 setup' 'Yellow'; Say '先关掉游戏。用官方启动器的话，把启动器也关掉。' 'Close the game first, and Minecraft''s own launcher too if you use it.'; Write-Host ''
try { Install } catch { Write-Host ''; Say '没有装完。关掉游戏和启动器，再双击一次。还是不行的话，把下面这行发给我们：' 'It is not finished. Close the game and the launcher and run this again. If it still fails, send us this line:' 'Red'; Write-Host "    $($_.Exception.Message)  ($($_.InvocationInfo.ScriptLineNumber))" }
