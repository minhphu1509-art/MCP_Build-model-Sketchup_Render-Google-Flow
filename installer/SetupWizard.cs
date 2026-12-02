using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Runtime.InteropServices;
using System.Windows.Forms;
using Microsoft.Win32;

namespace PhuDongMCPRenderSetup
{
    internal static class Program
    {
        private const string AppName = "PhuDong MCP Render";
        private const string AppVersion = "2.0.0";
        private const string Publisher = "PhuDong Arch Studio";
        private const string RegKeyPath = @"Software\Microsoft\Windows\CurrentVersion\Uninstall\PhuDongMCPRender";

        [STAThread]
        private static void Main(string[] args)
        {
            string projectDir = DetectProjectDir();
            bool silent = false;
            foreach (string arg in args)
            {
                if (string.Equals(arg, "/S", StringComparison.OrdinalIgnoreCase) ||
                    string.Equals(arg, "--silent", StringComparison.OrdinalIgnoreCase))
                {
                    silent = true;
                }
            }

            if (silent)
            {
                if (string.IsNullOrEmpty(projectDir))
                {
                    Environment.Exit(1);
                }
                PerformInstall(projectDir, true, true, true, false);
                return;
            }

            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new SetupForm(projectDir));
        }

        internal static string DetectProjectDir()
        {
            string baseDir = AppDomain.CurrentDomain.BaseDirectory.TrimEnd('\\');
            if (File.Exists(Path.Combine(baseDir, "PhuDongMCPRender.exe")) &&
                File.Exists(Path.Combine(baseDir, "studio_app.py")))
            {
                return baseDir;
            }

            DirectoryInfo parent = Directory.GetParent(baseDir);
            if (parent != null &&
                File.Exists(Path.Combine(parent.FullName, "PhuDongMCPRender.exe")) &&
                File.Exists(Path.Combine(parent.FullName, "studio_app.py")))
            {
                return parent.FullName;
            }

            string fallback = @"E:\@CODEX\MCP_Sketchup to Muse Video";
            if (File.Exists(Path.Combine(fallback, "studio_app.py")))
            {
                return fallback;
            }

            return baseDir;
        }

        internal static void CreateShortcut(string shortcutPath, string targetPath, string arguments, string workingDir, string iconPath, string description)
        {
            string dir = Path.GetDirectoryName(shortcutPath);
            if (!string.IsNullOrEmpty(dir) && !Directory.Exists(dir))
            {
                Directory.CreateDirectory(dir);
            }

            Type wshType = Type.GetTypeFromProgID("WScript.Shell");
            object shell = Activator.CreateInstance(wshType);
            try
            {
                object shortcut = wshType.InvokeMember(
                    "CreateShortcut",
                    System.Reflection.BindingFlags.InvokeMethod,
                    null,
                    shell,
                    new object[] { shortcutPath }
                );
                Type scType = shortcut.GetType();
                scType.InvokeMember("TargetPath", System.Reflection.BindingFlags.SetProperty, null, shortcut, new object[] { targetPath });
                if (!string.IsNullOrEmpty(arguments))
                    scType.InvokeMember("Arguments", System.Reflection.BindingFlags.SetProperty, null, shortcut, new object[] { arguments });
                if (!string.IsNullOrEmpty(workingDir))
                    scType.InvokeMember("WorkingDirectory", System.Reflection.BindingFlags.SetProperty, null, shortcut, new object[] { workingDir });
                if (!string.IsNullOrEmpty(iconPath) && File.Exists(iconPath))
                    scType.InvokeMember("IconLocation", System.Reflection.BindingFlags.SetProperty, null, shortcut, new object[] { iconPath + ",0" });
                if (!string.IsNullOrEmpty(description))
                    scType.InvokeMember("Description", System.Reflection.BindingFlags.SetProperty, null, shortcut, new object[] { description });
                scType.InvokeMember("Save", System.Reflection.BindingFlags.InvokeMethod, null, shortcut, null);
                Marshal.FinalReleaseComObject(shortcut);
            }
            finally
            {
                Marshal.FinalReleaseComObject(shell);
            }
        }

        internal static void PerformInstall(
            string projectDir,
            bool createDesktopShortcut,
            bool createStartMenuShortcut,
            bool registerUninstall,
            bool launchAfter)
        {
            string launcherExe = Path.Combine(projectDir, "PhuDongMCPRender.exe");
            string iconPath = Path.Combine(projectDir, "installer", "PhuDongMCPRender.ico");
            string uninstallScript = Path.Combine(projectDir, "installer", "uninstall_desktop_app.ps1");

            if (!File.Exists(launcherExe))
            {
                throw new FileNotFoundException("Khong tim thay PhuDongMCPRender.exe tai: " + launcherExe);
            }

            if (createDesktopShortcut)
            {
                string desktopLnk = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Desktop), AppName + ".lnk");
                CreateShortcut(
                    desktopLnk,
                    launcherExe,
                    "",
                    projectDir,
                    iconPath,
                    "PhuDong MCP Render - Dien hoa Do an Kien truc"
                );
            }

            if (createStartMenuShortcut)
            {
                string startMenuFolder = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Programs), AppName);
                string appLnk = Path.Combine(startMenuFolder, AppName + ".lnk");
                CreateShortcut(
                    appLnk,
                    launcherExe,
                    "",
                    projectDir,
                    iconPath,
                    "PhuDong MCP Render - Dien hoa Do an Kien truc"
                );

                if (File.Exists(uninstallScript))
                {
                    string uninstLnk = Path.Combine(startMenuFolder, "Go cai dat " + AppName + ".lnk");
                    CreateShortcut(
                        uninstLnk,
                        "powershell.exe",
                        "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File \"" + uninstallScript + "\"",
                        projectDir,
                        iconPath,
                        "Go cai dat PhuDong MCP Render"
                    );
                }
            }

            if (registerUninstall)
            {
                using (RegistryKey key = Registry.CurrentUser.CreateSubKey(RegKeyPath))
                {
                    if (key != null)
                    {
                        key.SetValue("DisplayName", AppName);
                        key.SetValue("DisplayVersion", AppVersion);
                        key.SetValue("Publisher", Publisher);
                        key.SetValue("InstallLocation", projectDir);
                        if (File.Exists(iconPath))
                        {
                            key.SetValue("DisplayIcon", iconPath);
                        }
                        key.SetValue(
                            "UninstallString",
                            "powershell.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File \"" + uninstallScript + "\""
                        );
                        key.SetValue("NoModify", 1, RegistryValueKind.DWord);
                        key.SetValue("NoRepair", 1, RegistryValueKind.DWord);
                    }
                }
            }

            if (launchAfter)
            {
                Process.Start(new ProcessStartInfo
                {
                    FileName = launcherExe,
                    WorkingDirectory = projectDir,
                    UseShellExecute = true
                });
            }
        }
    }

    internal sealed class SetupForm : Form
    {
        private readonly TextBox _txtPath;
        private readonly CheckBox _chkDesktop;
        private readonly CheckBox _chkStartMenu;
        private readonly CheckBox _chkRegistry;
        private readonly CheckBox _chkLaunch;
        private readonly Label _lblStatus;
        private readonly Button _btnInstall;

        public SetupForm(string initialDir)
        {
            Text = "Cai dat PhuDong MCP Render v2.0.0";
            Size = new Size(520, 380);
            FormBorderStyle = FormBorderStyle.FixedDialog;
            MaximizeBox = false;
            StartPosition = FormStartPosition.CenterScreen;
            BackColor = Color.FromArgb(247, 246, 243);
            Font = new Font("Segoe UI", 9.5f);

            var header = new Panel
            {
                Dock = DockStyle.Top,
                Height = 68,
                BackColor = Color.FromArgb(24, 24, 27),
                Padding = new Padding(18, 12, 18, 10)
            };
            header.Controls.Add(new Label
            {
                Text = "PhuDong MCP Render",
                ForeColor = Color.White,
                Font = new Font("Segoe UI", 14f, FontStyle.Bold),
                AutoSize = true,
                Location = new Point(18, 11)
            });
            header.Controls.Add(new Label
            {
                Text = "Cai dat ung dung Desktop (Desktop Shortcut · Start Menu · Windows Apps)",
                ForeColor = Color.FromArgb(180, 180, 186),
                Font = new Font("Segoe UI", 8.5f),
                AutoSize = true,
                Location = new Point(19, 39)
            });
            Controls.Add(header);

            Controls.Add(new Label
            {
                Text = "Thu muc ung dung PhuDong MCP Render:",
                Location = new Point(20, 84),
                AutoSize = true
            });

            _txtPath = new TextBox
            {
                Text = initialDir,
                Location = new Point(20, 106),
                Width = 385
            };
            Controls.Add(_txtPath);

            var btnBrowse = new Button
            {
                Text = "Chon...",
                Location = new Point(412, 104),
                Width = 75,
                Height = 25
            };
            btnBrowse.Click += (s, e) =>
            {
                using (var dlg = new FolderBrowserDialog { SelectedPath = _txtPath.Text })
                {
                    if (dlg.ShowDialog() == DialogResult.OK)
                    {
                        _txtPath.Text = dlg.SelectedPath;
                    }
                }
            };
            Controls.Add(btnBrowse);

            _chkDesktop = new CheckBox
            {
                Text = "Tao bieu tuong ngoai man hinh Desktop (PhuDong MCP Render)",
                Checked = true,
                Location = new Point(20, 146),
                AutoSize = true
            };
            Controls.Add(_chkDesktop);

            _chkStartMenu = new CheckBox
            {
                Text = "Tao loi tat trong Start Menu (tim kiem nhanh \"PhuDong\")",
                Checked = true,
                Location = new Point(20, 174),
                AutoSize = true
            };
            Controls.Add(_chkStartMenu);

            _chkRegistry = new CheckBox
            {
                Text = "Dang ky trong Windows Apps && Features (go cai dat chuan)",
                Checked = true,
                Location = new Point(20, 202),
                AutoSize = true
            };
            Controls.Add(_chkRegistry);

            _chkLaunch = new CheckBox
            {
                Text = "Mo PhuDong MCP Render ngay sau khi cai xong",
                Checked = true,
                Location = new Point(20, 230),
                AutoSize = true
            };
            Controls.Add(_chkLaunch);

            _lblStatus = new Label
            {
                Text = "San sang cai dat.",
                ForeColor = Color.FromArgb(100, 100, 106),
                Location = new Point(20, 266),
                Size = new Size(465, 22)
            };
            Controls.Add(_lblStatus);

            _btnInstall = new Button
            {
                Text = "Cai dat ngay",
                Location = new Point(292, 298),
                Size = new Size(110, 32),
                BackColor = Color.FromArgb(24, 24, 27),
                ForeColor = Color.White,
                FlatStyle = FlatStyle.Flat
            };
            _btnInstall.FlatAppearance.BorderSize = 0;
            _btnInstall.Click += OnInstallClick;
            Controls.Add(_btnInstall);

            var btnClose = new Button
            {
                Text = "Dong",
                Location = new Point(408, 298),
                Size = new Size(78, 32)
            };
            btnClose.Click += (s, e) => Close();
            Controls.Add(btnClose);
        }

        private void OnInstallClick(object sender, EventArgs e)
        {
            try
            {
                _btnInstall.Enabled = false;
                _lblStatus.Text = "Dang cai dat loi tat va dang ky ung dung...";
                Application.DoEvents();

                Program.PerformInstall(
                    _txtPath.Text.Trim(),
                    _chkDesktop.Checked,
                    _chkStartMenu.Checked,
                    _chkRegistry.Checked,
                    _chkLaunch.Checked
                );

                _lblStatus.ForeColor = Color.FromArgb(36, 97, 51);
                _lblStatus.Text = "Cai dat thanh cong! Ban co the mo PhuDong MCP Render tu Desktop.";
                MessageBox.Show(
                    "Da cai dat PhuDong MCP Render thanh cong!\nBan co the mo ung dung ngay tu bieu tuong Desktop hoac Start Menu.",
                    "Hoan tat cai dat",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Information
                );
                Close();
            }
            catch (Exception ex)
            {
                _btnInstall.Enabled = true;
                _lblStatus.ForeColor = Color.FromArgb(159, 47, 45);
                _lblStatus.Text = "Loi: " + ex.Message;
                MessageBox.Show(ex.Message, "Loi cai dat", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }
    }
}
