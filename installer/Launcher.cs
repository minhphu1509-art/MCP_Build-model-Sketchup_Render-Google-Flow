using System;
using System.Diagnostics;
using System.IO;
using System.Net.Sockets;
using System.Threading;
using System.Windows.Forms;

namespace PhuDongMCPRender
{
    internal static class Launcher
    {
        private const string Host = "127.0.0.1";
        private const int Port = 8765;
        private const string AppUrl = "http://127.0.0.1:8765";

        [STAThread]
        private static void Main()
        {
            string rootDir = AppDomain.CurrentDomain.BaseDirectory.TrimEnd('\\');
            string venvPython = Path.Combine(rootDir, ".venv", "Scripts", "python.exe");
            string studioScript = Path.Combine(rootDir, "studio_app.py");

            if (!File.Exists(studioScript))
            {
                MessageBox.Show(
                    "Khong tim thay studio_app.py tai:\n" + rootDir,
                    "PhuDong MCP Render",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Error
                );
                return;
            }

            if (!IsPortListening(Host, Port))
            {
                if (!File.Exists(venvPython))
                {
                    MessageBox.Show(
                        "Chua cai dat moi truong Python (.venv).\nVui long chay file install.bat trong thu muc du an truoc.",
                        "PhuDong MCP Render",
                        MessageBoxButtons.OK,
                        MessageBoxIcon.Warning
                    );
                    return;
                }

                try
                {
                    var psi = new ProcessStartInfo
                    {
                        FileName = venvPython,
                        Arguments = "\"" + studioScript + "\"",
                        WorkingDirectory = rootDir,
                        UseShellExecute = false,
                        CreateNoWindow = true,
                        WindowStyle = ProcessWindowStyle.Hidden
                    };
                    Process.Start(psi);
                }
                catch (Exception ex)
                {
                    MessageBox.Show(
                        "Khong the khoi dong may chu PhuDong MCP Render:\n" + ex.Message,
                        "PhuDong MCP Render",
                        MessageBoxButtons.OK,
                        MessageBoxIcon.Error
                    );
                    return;
                }

                // Wait up to 15s for FastAPI server on :8765
                int waitedMs = 0;
                while (!IsPortListening(Host, Port) && waitedMs < 15000)
                {
                    Thread.Sleep(300);
                    waitedMs += 300;
                }
            }

            OpenAppWindow();
        }

        private static bool IsPortListening(string host, int port)
        {
            try
            {
                using (var client = new TcpClient())
                {
                    IAsyncResult ar = client.BeginConnect(host, port, null, null);
                    bool ok = ar.AsyncWaitHandle.WaitOne(TimeSpan.FromMilliseconds(400));
                    if (!ok) return false;
                    client.EndConnect(ar);
                    return true;
                }
            }
            catch
            {
                return false;
            }
        }

        private static void OpenAppWindow()
        {
            string localApp = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
            string progFiles = Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles);
            string progFilesX86 = Environment.GetFolderPath(Environment.SpecialFolder.ProgramFilesX86);

            string[] browserCandidates =
            {
                Path.Combine(progFiles, "Google", "Chrome", "Application", "chrome.exe"),
                Path.Combine(progFilesX86, "Google", "Chrome", "Application", "chrome.exe"),
                Path.Combine(localApp, "Google", "Chrome", "Application", "chrome.exe"),
                Path.Combine(progFilesX86, "Microsoft", "Edge", "Application", "msedge.exe"),
                Path.Combine(progFiles, "Microsoft", "Edge", "Application", "msedge.exe")
            };

            foreach (string exe in browserCandidates)
            {
                if (File.Exists(exe))
                {
                    Process.Start(new ProcessStartInfo
                    {
                        FileName = exe,
                        Arguments = "--app=" + AppUrl + " --window-size=1480,920",
                        UseShellExecute = true
                    });
                    return;
                }
            }

            Process.Start(new ProcessStartInfo
            {
                FileName = AppUrl,
                UseShellExecute = true
            });
        }
    }
}
