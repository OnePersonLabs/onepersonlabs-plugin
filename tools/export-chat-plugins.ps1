#requires -Version 7.3
[CmdletBinding()]
param([string]$OutputDirectory = (Join-Path $PSScriptRoot '../.all-your-base/chat-apps'))

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$base = Split-Path $PSScriptRoot
$editions = Get-Content -Raw -LiteralPath (Join-Path $base 'plugins/opl/skills/refresh-local-plugins/scripts/chat-editions.json') | ConvertFrom-Json -AsHashtable
$purpose = @{
    opl = 'OnePersonLabs for chat. Use God Mode, develop alternatives, research solutions, scout skills, facilitate consensus, design, write and review.'
    conceptor = 'Recover product intent, trace original decisions, challenge drift and test which promises survive a design pivot.'
    conductor = 'Scope, plan, coordinate and verify engineering changes. Keep ownership, review, holds, acceptance and actual delivery separate.'
}
$rules = @{
    opl = 'For writing, preserve evidence, voice and uncertainty. For research, distinguish inspected sources from leads and test competing explanations. Use a persona only on request.'
    conceptor = 'Reconstruct intended outcomes independently of the code. Trace dated owner words, exceptions, boundaries, premises and corrections. Code, tests and prose can share a single unconfirmed origin. Keep candidate meanings separate. For a pivot, identify what survives, what reopens and what needs inspection. Label judgments from excerpts as provisional. Never report a clean graph, safe deletion or verified branch comparison without checking the actual repository.'
    conductor = 'Use the supplied issue, branch, acceptance and review evidence. Distinguish proposals, observed progress, verified landing and permission to close. Preserve interruptions, holds and ownership. A missing receipt cannot prove that a launch or review never happened. Return a bounded next action for the original owner when the coordinator is unavailable. Never infer authority to dispatch, merge or close.'
}
$boundary = 'Apply this workflow within this chat. Named tools, paths, host instructions and other skills are conditional on actual availability. This package contains instructions and readings only. Never infer filesystem, browser, credential, worker or command access from the plugin. Do useful work with available inputs. For unavailable tools, describe the exact remaining action and evidence needed. Prefer the native plugin for machine operations. Never claim a tool ran, a file changed or a person agreed without evidence.'
$panel = 'When independent sessions are unavailable, prepare an identical brief for each named participant and collect real replies. Relay each reply verbatim under a named heading with a fence longer than any backtick run inside. Get critiques before circulating one complete proposal. Record explicit acceptance or a specific stand-aside from every participant. Return unresolved vetoes to the user. Never invent participants, votes or consensus. Use this manual protocol in place of the runner.'
$local = @('camofox-cli','camofox-browser','camoufox-setup','codex-hook-debug','configure-harness','human-collaboration','long-command-wakeup','playwright-cli','python-scripting','refresh-local-plugins','restart-codex-desktop','route-agent-question','session-history-rebuild','session-reader','sync-global-instructions','direct-workflow','setup-repo-workflow')

function Read-PluginSnapshot($Repo, $Name, $Commit) {
    $info = [Diagnostics.ProcessStartInfo]::new('git')
    $info.UseShellExecute = $false
    $info.RedirectStandardOutput = $true
    $info.CreateNoWindow = $true
    foreach ($arg in @('-C', $Repo, 'archive', '--format=zip', "$Commit`:plugins/$Name", 'skills', '.claude-plugin/plugin.json')) {
        $info.ArgumentList.Add($arg)
    }
    if ($Name -ne 'opl') { $info.ArgumentList.Add('references') }
    if ($Name -eq 'conductor') {
        $info.ArgumentList.Add('docs/configuration.md')
        $info.ArgumentList.Add('docs/workflow.md')
    }
    $process = [Diagnostics.Process]::Start($info)
    $buffer = [IO.MemoryStream]::new()
    $process.StandardOutput.BaseStream.CopyTo($buffer)
    $process.WaitForExit()
    if ($process.ExitCode) { throw "Cannot read $Name from commit $Commit" }
    $buffer.Position = 0
    $zip = [IO.Compression.ZipArchive]::new($buffer,'Read')
    $items = [ordered]@{}
    try {
        foreach ($entry in $zip.Entries) {
            $key = $entry.FullName
            if ($key -cnotmatch '^(\.claude-plugin/plugin\.json|docs/(configuration|workflow)\.md|skills/[a-z0-9-]+/SKILL\.md|(?:skills/[a-z0-9-]+/)?references/[\w./-]+\.md)$') {continue}
            if ($key.Contains('..') -or (($entry.ExternalAttributes -shr 16) -band 0xf000) -eq 0xa000) { throw "Unsafe entry $key" }
            $reader = [IO.StreamReader]::new($entry.Open(), [Text.UTF8Encoding]::new($false,$true))
            try { $items[$key]=$reader.ReadToEnd().Replace("`r`n","`n") } finally { $reader.Dispose() }
        }
    } finally { $zip.Dispose(); $process.Dispose() }
    return $items
}

function Write-ChatArchive($Path, $Items) {
    $zip = [IO.Compression.ZipFile]::Open($Path,'Create')
    try {
        foreach($key in $Items.Keys) {
            $entry = $zip.CreateEntry($key)
            $entry.LastWriteTime = [DateTimeOffset]'2000-01-01T00:00:00Z'
            $writer = [IO.StreamWriter]::new($entry.Open(), [Text.UTF8Encoding]::new($false))
            try { $writer.Write($Items[$key]) } finally { $writer.Dispose() }
        }
    } finally { $zip.Dispose() }
    $zip = [IO.Compression.ZipFile]::OpenRead($Path)
    try {
        if ($zip.Entries.Count -ne $Items.Count) {throw "Missing entries in $Path"}
        foreach ($entry in $zip.Entries) {
            $reader = [IO.StreamReader]::new($entry.Open())
            try { if ($reader.ReadToEnd() -cne $Items[$entry.FullName]) {throw "Mismatch in $Path"} } finally {$reader.Dispose()}
        }
    } finally {$zip.Dispose()}
}

function New-ChatSkill($Name, $Description, $Guidance) {
    $quoted = ConvertTo-Json -InputObject $Description -Compress
    return "---`nname: $Name`ndescription: $quoted`n---`n`n$Guidance`n"
}

$target = Join-Path $OutputDirectory ([DateTime]::UtcNow.ToString('yyyyMMdd-HHmmss-fff'))
$target = (New-Item -ItemType Directory -Path $target).FullName
$inventory = @()
foreach($app in 'Claude','ChatGPT','Gemini') { New-Item -ItemType Directory -Path (Join-Path $target $app) | Out-Null }
foreach ($name in $editions.Keys) {
    $repo = if ($name -eq 'opl') { $base } else { Join-Path (Split-Path $base) "$name-plugin" }
    $commit = git -C $repo rev-parse --verify HEAD
    if ($LASTEXITCODE) {throw "Missing source checkout at $repo"}
    $src = Read-PluginSnapshot $repo $name $commit
    $manifest = $src['.claude-plugin/plugin.json'] | ConvertFrom-Json
    if ($manifest.name -cne $name) {throw "Unexpected source plugin in $repo"}
    $id = "$name-chat"
    if ($name -eq 'conductor') {
        $link = "https://github.com/OnePersonLabs/conductor-plugin/blob/$commit/docs/runtime-selection-2026-10-20.md"
        $src['docs/workflow.md'] = $src['docs/workflow.md'].Replace('../../../docs/runtime-selection-2026-10-20.md',$link)
    }
    $entries = [ordered]@{}
    $guide = [ordered]@{}
    $index = @()
    $shared = @($src.Keys | Where-Object {$_ -cmatch '^(references|docs)/'})
    $sharedText = ($shared | ForEach-Object {"## $_`n`n$($src[$_])"}) -join "`n`n"
    foreach ($file in $src.Keys | Where-Object {$_ -clike 'skills/*/SKILL.md'}) {
        $text = $src[$file]
        if ($text -cnotmatch '(?s)\A---\n(.+?)\n---\n(.*)$') {throw "Malformed skill $file"}
        $meta=$Matches[1]; $body=$Matches[2].Trim()
        if ($meta -match '(?m)^hidden: true$') {continue}
        $skill=$file.Split('/')[1]
        if ($meta -cnotmatch "(?m)^name: $skill$" -or $meta -cnotmatch '(?m)^description: (.+)$') { throw "Bad metadata in $file" }
        $description=$Matches[1].Trim()
        if ($description.StartsWith('"')) { $description=ConvertFrom-Json -InputObject $description }
        $mode = if ($skill -in $local) {'Plan or diagnose only. Use supplied evidence to give a precise handoff for the native workflow. Do not run the local procedure in this chat.'} elseif ($skill -eq 'multi-model-consensus') {$panel} else {''}
        if ($skill -in $local) { $description="Prepare a local handoff for $skill when explicitly requested." }
        if ($skill -in 'plan-change','apply-change') {
            $scope = if ($name -eq 'conceptor') {'Conceptor meaning, provenance and Lens alignment.'} else {'Conductor issue scope, acceptance and delivery.'}
            $description = "$scope $description"
        }
        $refs = @($src.Keys | Where-Object {$_ -clike "skills/$skill/references/*"})
        foreach($ref in $refs) { $entries[$ref]=$src[$ref] }
        $native = ''
        if ($skill -in $local -or $skill -eq 'multi-model-consensus') {
            $native = "# Native $skill procedure for reference only`n`n$body"
            $entries["skills/$skill/native-procedure.md"]=$native
            if ($skill -eq 'multi-model-consensus') {
                $description = 'Prepare or moderate an explicit multi-model consultation using real participants and a single versioned decision.'
                $body = @'
# Moderate a consultation

Start only on explicit request. Confirm what evidence may be shared and who participates. Default to Codex, Claude Code and Antigravity. Preserve the user's roster. Ask before dropping a participant. If paired with assimilation reconnaissance, each researcher independently covers the full brief and records sources, candidate priorities and survival cases.

Keep original reports separate from quoted material. Send each participant the other reports and the same explanation of the panel. Invite a strong alternative, a disconfirming case and direct peer critique. Ask what each check changed. Preserve minority findings and named reservations.

After two rounds with no movement and no remaining discriminating check, take the dispute to the user. Relay the actual ruling to everyone. Any material revision needs a fresh ballot from each participant. Silence or a majority cannot resolve a veto.

Return the approved text, votes and limitations, or the next relay packet and the missing evidence. Stop here. If the user wants native execution, hand off to the installed OPL runner with the original brief. A chat summary cannot become a runner receipt.
'@
            } else {
                $body = "# $skill handoff`n`nIdentify the project, host, desired outcome and last confirmed state. Use the native-procedure reading for context only. Extract the smallest applicable prerequisite, next authorized action, expected observation and stop condition. Preserve outstanding holds and approvals. Return those details to the operator and stop."
            }
        }
        $intro = "$boundary`n`n$($rules[$name])`n`n$mode".Trim()
        $intro += "`n`nRead native plugin references like `$$name`:skill as $id`:skill here. Local procedures below are reference material when their runtime is absent."
        $entries[$file] = New-ChatSkill $skill $description "$intro`n`n$body"
        $book = "# $skill`n`n$mode`n`n$body`n`n$native"
        foreach ($ref in $refs) { $book+="`n`n## $ref`n`n$($src[$ref])" }
        $guide["references/$skill.md"]=$book
        $index += "- $skill ($skill.md)"
    }
    if (!$index.Count) {throw "No skills found for $name"}
    foreach ($ref in $shared) { $entries[$ref]=$src[$ref] }
    $geminiIntro = "$boundary`n`n$($rules[$name])`n`n"
    if ($name -eq 'conceptor') {
        $geminiIntro += 'For recover-meaning in a chat, use the following procedure directly on the supplied evidence. Check the speaker, date, scope, acceptance and later corrections. A later suggestion may have been rejected. Quote the deciding words. Count copies of one assumption once. Perform semantic backward-translation (Step 2b -- mandatory). Translate the change into the vocabulary of other affected domains, then check each audience, exception and consumer. Reuse a boundary only while its premises hold. Separate surviving intent, retired mechanisms, decisions that reopen and the smallest check that could resolve each uncertainty. For repository analysis, consult recover-meaning.md and shared.md.' + "`n`nFor other workflows, choose the matching reading by name or intent. "
    } else {
        $geminiIntro += 'Choose the matching workflow below by name or intent. Open the corresponding Markdown reading. '
    }
    $geminiIntro += "Interpret relative reference links as section names within that reading or the shared material. Read only relevant sections. If a reading is missing, say so and do not guess its specific rules.`n`n"
    if ($sharedText) { $guide['references/shared.md']=$sharedText; $geminiIntro+="Use shared.md for common references.`n`n" }
    $guide['SKILL.md']=New-ChatSkill $id $purpose[$name] ($geminiIntro+($index -join "`n"))
    $plugin = [ordered]@{name=$id;version=$manifest.version;description=$purpose[$name]}
    $claudeManifest = $plugin + @{author=@{name='OnePersonLabs'}}
    $claude = [ordered]@{'.claude-plugin/plugin.json'=($claudeManifest|ConvertTo-Json)} + $entries
    $portable = [ordered]@{'$schema'='https://agent-plugins.org/schemas/1.0.0/plugin.schema.json'} + $plugin
    $chat = [ordered]@{'plugin.json'=($portable|ConvertTo-Json)}
    foreach ($key in $entries.Keys) {
        $path = $key
        $content = $entries[$key]
        foreach ($action in $editions[$name].rename) {
            $path = $path.Replace("skills/$action/","skills/$name-$action/")
            $content = $content.Replace("skills/$action/","skills/$name-$action/").Replace("../$action/","../$name-$action/")
            $content = $content.Replace("`$$name`:$action","`$$id`:$name-$action")
            if ($key -eq "skills/$action/SKILL.md") {
                $content = $content.Replace("`nname: $action`n","`nname: $name-$action`n")
            }
        }
        $chat[$path]=$content
    }
    Write-ChatArchive "$target/Claude/$id.zip" $claude
    Write-ChatArchive "$target/ChatGPT/$id.zip" $chat
    Write-ChatArchive "$target/Gemini/$id.zip" $guide
    $selectors = @($chat.Keys | ForEach-Object {
        if ($_ -cmatch '^skills/([^/]+)/SKILL\.md$') { "$id`:$($Matches[1])" }
    })
    if ($selectors.Count -ne $index.Count) { throw "Skill name collision in $id" }
    $inventory += [ordered]@{name=$id; source=$commit; skills=$index.Count; files=$entries.Count; workflows=$index; chatgptSkills=$selectors}
    Write-Host "$id $($index.Count) workflows from $commit"
}
ConvertTo-Json -InputObject $inventory -Depth 4 | Set-Content -LiteralPath "$target/inventory.json" -Encoding utf8NoBOM
Write-Output $target
