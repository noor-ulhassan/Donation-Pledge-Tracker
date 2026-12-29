; Inno Setup script. It packs dist\DonationPledgeTracker into one setup file.
; The user's records are in %LOCALAPPDATA%\DonationPledgeTracker and are kept when the app is removed.

[Setup]
AppId=DonationPledgeTracker075
AppName=Donation Pledge Tracker
AppVersion=1.0
DefaultDirName={autopf}\Donation Pledge Tracker
DefaultGroupName=Donation Pledge Tracker
PrivilegesRequired=lowest
SetupIconFile=..\assets\icon.ico
UninstallDisplayIcon={app}\DonationPledgeTracker.exe
OutputDir=..\dist
OutputBaseFilename=DonationPledgeTrackerSetup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"

[Files]
Source: "..\dist\DonationPledgeTracker\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Donation Pledge Tracker"; Filename: "{app}\DonationPledgeTracker.exe"
Name: "{autodesktop}\Donation Pledge Tracker"; Filename: "{app}\DonationPledgeTracker.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\DonationPledgeTracker.exe"; Description: "Open Donation Pledge Tracker"; Flags: postinstall nowait skipifsilent
