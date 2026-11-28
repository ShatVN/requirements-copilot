; Inno Setup 6 script for "Requirements analyzer" (per-user install).
; Build: ISCC.exe installer\requirements-analyzer.iss
; Output: dist\Requirements-analyzer-setup-1.0.0.exe
;
; Notes:
; - Per-user install (no admin rights), like the official Ollama installer.
; - Optional tasks: install Ollama (downloaded from ollama.com, silent) and
;   download the qwen2.5:7b model (~4.7 GB, visible console with progress).
; - The model is NOT packed into the installer; it is pulled at install time.

#define MyAppName "Requirements analyzer"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "ShatVN"
#define MyAppURL "https://github.com/ShatVN/requirements-copilot"
#define MyAppExeName "Requirements analyzer.exe"
#define OllamaSetupUrl "https://ollama.com/download/OllamaSetup.exe"
#define ModelTag "qwen2.5:7b"
#define ModelMinFreeMB 7000

[Setup]
AppId={{8D4F2A36-7C19-4E5B-A0D3-91E4B6C8F2A7}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
DefaultDirName={localappdata}\Programs\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
LicenseFile=..\LICENSE
OutputDir=..\dist
OutputBaseFilename=Requirements-analyzer-setup-{#MyAppVersion}
SetupIconFile=..\assets\app.ico
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesInstallIn64BitMode=x64
UninstallDisplayName={#MyAppName}
UninstallDisplayIcon={app}\{#MyAppExeName}

[Tasks]
Name: "desktopicon"; \
    Description: "Create a &desktop shortcut"; \
    GroupDescription: "Additional icons:"; \
    Flags: unchecked
Name: "installollama"; \
    Description: "Install Ollama runtime (downloaded from ollama.com, needs internet)"; \
    GroupDescription: "Ollama runtime (required for the local AI model):"; \
    Flags: unchecked; \
    Check: OllamaMissing
Name: "pullmodel"; \
    Description: "Download the {#ModelTag} model (~4.7 GB, needs internet, 10-20 min)"; \
    GroupDescription: "Ollama runtime (required for the local AI model):"; \
    Flags: unchecked; \
    Check: ModelMissing

[Files]
Source: "..\dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{userdesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; \
    Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; \
    Flags: nowait postinstall skipifsilent

[Code]
var
  OllamaJustInstalled: Boolean;

function FindOllamaExe: String;
begin
  Result := ExpandConstant('{localappdata}\Programs\Ollama\ollama.exe');
  if FileExists(Result) then
    exit;
  Result := ExpandConstant('{localappdata}\Ollama\ollama.exe');
  if FileExists(Result) then
    exit;
  Result := ExpandConstant('{pf}\Ollama\ollama.exe');
  if FileExists(Result) then
    exit;
  Result := FileSearch('ollama.exe', GetEnv('PATH'));
end;

function OllamaInstalled: Boolean;
begin
  Result := FindOllamaExe <> '';
end;

function OllamaMissing: Boolean;
begin
  Result := not OllamaInstalled;
end;

function ModelManifestPath: String;
var
  BaseDir: String;
begin
  BaseDir := GetEnv('OLLAMA_MODELS');
  if BaseDir = '' then
    BaseDir := ExpandConstant('{localappdata}\Ollama\models');
  Result := BaseDir + '\manifests\registry.ollama.ai\library\qwen2.5\7b';
end;

function ModelInstalled: Boolean;
begin
  Result := FileExists(ModelManifestPath);
end;

function ModelMissing: Boolean;
begin
  Result := not ModelInstalled;
end;

function DownloadOllamaSetup(const TargetPath: String): Boolean;
var
  CurlPath: String;
  RC: Integer;
begin
  CurlPath := ExpandConstant('{sys}\curl.exe');
  if FileExists(CurlPath) then
    Result := Exec(CurlPath,
      Format('-L --fail --progress-bar -o "%s" "{#OllamaSetupUrl}"', [TargetPath]),
      '', SW_SHOWNORMAL, ewWaitUntilTerminated, RC)
  else
    Result := Exec(ExpandConstant('{sys}\WindowsPowerShell\v1.0\powershell.exe'),
      Format('-NoProfile -ExecutionPolicy Bypass -Command ' +
        '"$ProgressPreference=''Continue''; ' +
        '[Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; ' +
        'Invoke-WebRequest -Uri ''{#OllamaSetupUrl}'' -OutFile ''%s''"', [TargetPath]),
      '', SW_SHOWNORMAL, ewWaitUntilTerminated, RC);
end;

function NextButtonClick(CurPageID: Integer): Boolean;
var
  FreeMB, TotalMB: Cardinal;
begin
  Result := True;
  if CurPageID = wpReady then
  begin
    if IsTaskSelected('pullmodel') and (not ModelInstalled) then
    begin
      if (not OllamaInstalled) and (not IsTaskSelected('installollama')) then
      begin
        MsgBox(
          'The model download requires Ollama.' + #13#10 +
          'Enable "Install Ollama runtime" above, or install Ollama yourself and run this installer again.',
          mbError, MB_OK);
        Result := False;
        exit;
      end;
      if GetSpaceOnDisk(ExpandConstant('{localappdata}'), True, FreeMB, TotalMB) then
      begin
        if FreeMB < {#ModelMinFreeMB} then
        begin
          MsgBox(
            Format('Not enough disk space for the model.' + #13#10 +
              'Need at least %d MB free on the drive holding your user profile; found %d MB.', [{#ModelMinFreeMB}, FreeMB]),
            mbError, MB_OK);
          Result := False;
          exit;
        end;
      end;
    end;
  end;
end;

procedure InstallOllama;
var
  SetupPath: String;
  RC: Integer;
begin
  SetupPath := ExpandConstant('{tmp}\OllamaSetup.exe');
  if not DownloadOllamaSetup(SetupPath) then
  begin
    MsgBox(
      'Downloading Ollama failed.' + #13#10 +
      'Check your internet connection and try again, or install Ollama manually from https://ollama.com',
      mbError, MB_OK);
    exit;
  end;
  if not Exec(SetupPath, '/VERYSILENT /NORESTART /SUPPRESSMSGBOXES',
      '', SW_HIDE, ewWaitUntilTerminated, RC) then
  begin
    MsgBox(
      'Installing Ollama failed.' + #13#10 +
      'Install it manually from https://ollama.com, then run this installer again.',
      mbError, MB_OK);
    exit;
  end;
  OllamaJustInstalled := True;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  OllamaExe: String;
  RC: Integer;
begin
  if CurStep <> ssPostInstall then
    exit;

  if IsTaskSelected('installollama') and (not OllamaInstalled) then
    InstallOllama;

  OllamaExe := FindOllamaExe;
  if IsTaskSelected('pullmodel') and (not ModelInstalled) then
  begin
    if OllamaExe = '' then
    begin
      MsgBox(
        'Ollama was not found, so the model was not downloaded.' + #13#10 +
        'Install Ollama from https://ollama.com, then run this installer again to download the model.',
        mbError, MB_OK);
      exit;
    end;
    if OllamaJustInstalled then
    begin
      Exec(OllamaExe, 'serve', '', SW_HIDE, ewNoWait, RC);
      Exec(ExpandConstant('{cmd}'), '/c timeout /t 2 /nobreak', '', SW_HIDE,
        ewWaitUntilTerminated, RC);
    end;
    Exec(OllamaExe, 'pull {#ModelTag}', '', SW_SHOWNORMAL, ewNoWait, RC);
  end;
end;
