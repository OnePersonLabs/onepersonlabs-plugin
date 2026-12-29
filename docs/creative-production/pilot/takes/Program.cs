using System;
using System.IO;
using System.Windows;
using System.Windows.Controls;

namespace Takes;

static class Program
{
    [STAThread]
    static int Main(string[] args)
    {
        var app = new Application();
        if (args is ["--self-test"])
        {
            Test();
            return 0;
        }
        string folder = Environment.GetEnvironmentVariable("FOLIO_TAKES_HOME")
            ?? Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "FolioTakes");
        try
        {
            using var book = new Notebook(folder);
            return app.Run(new Desk(book));
        }
        catch (Exception error)
        {
            MessageBox.Show(error.Message, "Folio could not open the notebook");
            return 1;
        }
    }

    static void Test()
    {
        var folder = Directory.CreateTempSubdirectory("folio-test-");
        try
        {
            using (var first = new Notebook(folder.FullName))
            {
                first.Start();
                first.Advance(false);
                first.Advance(true);
                first.Annotate("Soft rain");
                first.Assign(true);
                first.Start();
                first.Advance(false);
            }
            using var reopened = new Notebook(folder.FullName);
            Require(reopened.Recovered is { Blocks: 2, Pending: false });
            reopened.Assign(false);
            var window = new Desk(reopened);
            window.Show();
            window.UpdateLayout();
            Require(window.Wave.Children.Count > 0 && window.PlayA.IsEnabled && window.PlayB.IsEnabled);
            window.Library.SelectedIndex = 1;
            Require(window.Note.Text == "Soft rain");
            window.Note.Text = "Soft rain, close";
            window.Record.RaiseEvent(new RoutedEventArgs(Button.ClickEvent));
            Require(reopened.Current is { Pending: true, Number: 3 } && !window.Library.IsEnabled);
            window.Record.RaiseEvent(new RoutedEventArgs(Button.ClickEvent));
            Require(reopened.Current is { Pending: false } && window.Audition.IsEnabled);
            window.Library.SelectedIndex = 2;
            window.Close();

            reopened.Export(Path.Combine(folder.FullName, "rain.wav"));
            var bytes = File.ReadAllBytes(Path.Combine(folder.FullName, "rain.wav"));
            Require(bytes.Length == 16044 && bytes.AsSpan(0, 4).SequenceEqual("RIFF"u8));
            Require(!bytes.AsSpan().SequenceEqual(reopened.State.Takes[1].Wav()));
            reopened.Dispose();
            using var saved = new Notebook(folder.FullName);
            Require(saved.Current?.Note == "Soft rain, close" && saved.State is { A: 1, B: 2 });
            Console.WriteLine("PASS: record and stop, recovery, comparison, window, note, WAV export.");
        }
        finally
        {
            folder.Delete(true);
        }
    }

    static void Require(bool condition)
    {
        if (!condition) throw new InvalidDataException("Folio self-test failed.");
    }
}
