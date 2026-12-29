using System;
using System.IO;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;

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
        var folder = Directory.CreateDirectory(Path.Combine(AppContext.BaseDirectory, $"folio-test-{Guid.NewGuid():N}"));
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
            void Press(Key key) => window.RaiseEvent(new KeyEventArgs(Keyboard.PrimaryDevice,
                PresentationSource.FromVisual(window), 0, key) { RoutedEvent = Keyboard.PreviewKeyDownEvent });
            Require(window.Wave.Children.Count > 0 && window.PlayA.IsEnabled && window.PlayB.IsEnabled);
            Require(window.Library.Items.Count == 2 && window.Library.Items[1].ToString()!.Contains("Take 01"));
            window.Cue.Value = 0.25;
            window.PlayA.RaiseEvent(new RoutedEventArgs(Button.ClickEvent));
            Require(reopened.State is { Selected: 1, Cue: 1 } && window.Note.Text == "Soft rain");
            window.PlayB.RaiseEvent(new RoutedEventArgs(Button.ClickEvent));
            Press(Key.Escape);
            Require(window.Status.Text == "Playback stopped.");
            Require(reopened.State is { Selected: 2, Cue: 1 } && window.Note.Text == "");
            window.Note.Text = "Second gust";
            var checkpoint = System.Text.Json.JsonSerializer.Deserialize<Pages>(
                File.ReadAllText(Path.Combine(folder.FullName, "notebook.json")));
            Require(checkpoint is { Selected: 2, A: 1, B: 2, Cue: 1 } && checkpoint.Takes[1].Note == "Second gust");
            Require(reopened.Current!.Wav(1).Length == 8044);
            var firstLabel = window.Library.Items[1];
            window.Library.SelectedIndex = 1;
            Require(ReferenceEquals(window.Library.Items[1], firstLabel));
            Require(window.Note.Text == "Soft rain");
            window.Note.Text = "Soft rain, close";
            window.Record.Focus();
            Press(Key.R);
            Require(reopened.Current is { Pending: true, Number: 3 } && !window.Library.IsEnabled);
            Press(Key.Escape);
            Require(reopened.Current.Pending && window.Status.Text.Contains("Press R to stop"));
            Press(Key.R);
            Require(reopened.Current is { Pending: false } && window.Audition.IsEnabled);
            window.Library.SelectedIndex = 2;
            window.Cue.Value = 0.25;
            window.Close();

            reopened.Export(Path.Combine(folder.FullName, "rain.wav"));
            var bytes = File.ReadAllBytes(Path.Combine(folder.FullName, "rain.wav"));
            Require(bytes.Length == 16044 && bytes.AsSpan(0, 4).SequenceEqual("RIFF"u8));
            Require(!bytes.AsSpan().SequenceEqual(reopened.State.Takes[1].Wav()));
            reopened.Dispose();
            using var saved = new Notebook(folder.FullName);
            Require(saved.Current?.Note == "Soft rain, close" && saved.State is { A: 1, B: 2, Cue: 1 });
            var restored = new Desk(saved) { Width = 910, Height = 620 };
            restored.Show();
            var surface = (FrameworkElement)restored.Content;
            surface.Measure(new Size(894, 581));
            surface.Arrange(new Rect(0, 0, 894, 581));
            restored.UpdateLayout();
            Require(restored.Cue.Value == 0.25 && restored.Note.Text == "Soft rain, close");
            Require(restored.Library.Items[0].ToString()!.Contains("Take 03")
                && restored.Library.Items[1].ToString()!.Contains("Take 02"));
            Require(restored.PlayA.Content.ToString()!.Contains("Selected") && restored.Note.ActualHeight > 40);
            restored.Close();
            Console.WriteLine("PASS: recording, recovery, A/B switching, live checkpoint, restored cue and notes, WAV export.");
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
