using System;
using System.Diagnostics;
using System.IO;
using System.Media;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using System.Windows.Media;
using System.Windows.Threading;
using Microsoft.Win32;

namespace Takes;

public partial class Desk : Window
{
    readonly Notebook book;
    readonly DispatcherTimer timer = new() { Interval = TimeSpan.FromMilliseconds(250) };
    readonly SoundPlayer speaker = new();
    readonly Stopwatch playback = new();
    int startBlock;
    bool updating;

    public Desk(Notebook book)
    {
        this.book = book;
        InitializeComponent();
        timer.Tick += (_, _) =>
        {
            if (playback.IsRunning) AdvancePlayback();
            else Tick(false);
        };
        Closed += (_, _) =>
        {
            timer.Stop();
            speaker.Stop();
            speaker.Dispose();
        };
        Refresh();
        Status.Text = book.Recovered is { } take
            ? $"Recovered {take.Title} after interruption · {take.Duration}"
            : book.Current is { } current
                ? $"Restored {current.Title} at {book.State.Cue / 4.0:0.00} s."
                : "Record a take to start.";
    }

    void Refresh()
    {
        updating = true;
        var take = book.Current;
        bool recording = take?.Pending == true;
        while (Library.Items.Count < book.State.Takes.Count)
        {
            var entry = book.State.Takes[Library.Items.Count];
            Library.Items.Insert(0, $"{entry.Title}     {entry.Duration}");
        }
        if (take != null)
        {
            int index = Library.Items.Count - take.Number;
            string label = $"{take.Title}     {take.Duration}";
            if (!label.Equals(Library.Items[index])) Library.Items[index] = label;
            Library.SelectedIndex = index;
            Library.ScrollIntoView(Library.SelectedItem);
        }
        Library.IsEnabled = !recording;
        Record.Content = recording ? "■  Stop simulation" : "●  Record simulated take";
        Record.SetValue(System.Windows.Automation.AutomationProperties.NameProperty, Record.Content);
        Kind.Text = recording ? "RECORDING SIMULATED NOISE" : take?.Recovered == true
            ? "RECOVERED SIMULATION" : "SIMULATED NOISE";
        Heading.Text = take == null ? "New notebook" : $"{take.Title}    /    {take.Duration}";
        Empty.Visibility = take == null ? Visibility.Visible : Visibility.Collapsed;
        Actions.IsEnabled = Editor.IsEnabled = take != null && !recording;
        if (Note.Text != (take?.Note ?? "")) Note.Text = take?.Note ?? "";
        SetA.IsEnabled = SetB.IsEnabled = Actions.IsEnabled;
        ShowCue();
        Slot(PlayA, "A", book.State.A, recording);
        Slot(PlayB, "B", book.State.B, recording);
        DrawWave();
        updating = false;
    }

    void Slot(Button button, string label, int number, bool recording)
    {
        button.IsEnabled = number > 0 && !recording;
        bool selected = number > 0 && number == book.State.Selected;
        button.Background = selected ? Brushes.PeachPuff : Brushes.Gainsboro;
        button.Content = number == 0 ? $"{label}  ·  Empty" :
            $"{label}  ·  Take {number:00}" + (selected ? "  ·  Selected" : "");
        System.Windows.Automation.AutomationProperties.SetName(button, $"Play {button.Content}");
    }

    void ShowCue()
    {
        bool previous = updating;
        updating = true;
        Cue.Maximum = ((book.Current?.Blocks ?? 1) - 1) / 4.0;
        Cue.IsEnabled = Actions.IsEnabled && Cue.Maximum > 0;
        Cue.Value = book.State.Cue / 4.0;
        Position.Text = $"From {Cue.Value:0.00} s";
        updating = previous;
    }

    void Seek(object sender, RoutedPropertyChangedEventArgs<double> e)
    {
        if (updating || book.Current == null) return;
        StopPlayback();
        if (Try(() => book.Select(book.State.Selected, (int)Math.Round(e.NewValue * 4))))
            Status.Text = "Listening position saved.";
        ShowCue();
    }

    void StopPlayback()
    {
        if (!playback.IsRunning) return;
        timer.Stop();
        playback.Reset();
        speaker.Stop();
    }

    void AdvancePlayback()
    {
        int block = startBlock + (int)(playback.ElapsedMilliseconds / 250);
        if (block >= book.Current!.Blocks)
        {
            StopPlayback();
            block = 0;
            Status.Text = "Playback finished.";
        }
        if (block != book.State.Cue && !Try(() => book.Select(book.State.Selected, block)))
            StopPlayback();
        ShowCue();
    }

    void ResizeWave(object sender, SizeChangedEventArgs e) => DrawWave();

    void DrawWave()
    {
        Wave.Children.Clear();
        if (book.Current is not { } take || Wave.ActualWidth < 4) return;
        var samples = take.Samples();
        int columns = (int)(Wave.ActualWidth / 4);
        double center = Wave.ActualHeight / 2;
        var shape = new StreamGeometry();
        using (var pen = shape.Open())
        {
            for (int column = 0; column < columns; column++)
            {
                int peak = 0;
                for (int i = column * samples.Length / columns; i < (column + 1) * samples.Length / columns; i++)
                    peak = Math.Max(peak, Math.Abs((int)samples[i]));
                double extent = Math.Clamp(peak / 190.0, 1, center - 4);
                double x = column * 4 + 2;
                pen.BeginFigure(new Point(x, center - extent), false, false);
                pen.LineTo(new Point(x, center + extent), true, false);
            }
        }
        Wave.Children.Add(new System.Windows.Shapes.Path
        {
            Data = shape, Stroke = new SolidColorBrush(Color.FromRgb(192, 77, 36)), StrokeThickness = 2
        });
    }

    bool Try(Action action)
    {
        try
        {
            action();
            return true;
        }
        catch (Exception error) when (error is IOException or UnauthorizedAccessException or InvalidOperationException)
        {
            Status.Text = error.Message;
            return false;
        }
    }

    void ToggleRecord(object sender, RoutedEventArgs e)
    {
        if (book.Current?.Pending == true)
        {
            Tick(true);
            return;
        }
        if (!SaveDraft() || !Try(book.Start)) return;
        StopPlayback();
        Refresh();
        Status.Text = "Recording simulated noise. Press R to stop.";
        timer.Start();
    }

    void Tick(bool stop)
    {
        timer.Stop();
        if (!Try(() => book.Advance(stop)))
        {
            Status.Text += " Press Stop to retry saving.";
            return;
        }
        Refresh();
        if (book.Current!.Pending) timer.Start();
        else Status.Text = $"{book.Current.Title} saved locally.";
    }

    bool SaveDraft() => book.Current is not { } take || take.Note == Note.Text
        || Try(() => book.Annotate(Note.Text));

    void EditNote(object sender, TextChangedEventArgs e)
    {
        if (!updating && SaveDraft()) Status.Text = "Note saved.";
    }

    void SaveNote(object sender, RoutedEventArgs e)
    {
        if (SaveDraft()) Status.Text = "Note saved.";
    }

    protected override void OnClosing(System.ComponentModel.CancelEventArgs e)
    {
        e.Cancel = !SaveDraft();
        if (!e.Cancel && book.Current?.Pending == true)
            e.Cancel = !Try(() => book.Advance(true));
        base.OnClosing(e);
    }

    void SelectTake(object sender, SelectionChangedEventArgs e)
    {
        if (updating || Library.SelectedIndex < 0) return;
        int number = Library.Items.Count - Library.SelectedIndex;
        if (!SaveDraft() || !Try(() => book.Select(number)))
        {
            updating = true;
            Library.SelectedIndex = Library.Items.Count - book.State.Selected;
            updating = false;
            return;
        }
        StopPlayback();
        Refresh();
        Status.Text = $"{book.Current!.Title} selected.";
    }

    void AssignA(object sender, RoutedEventArgs e) => Assign(true);
    void AssignB(object sender, RoutedEventArgs e) => Assign(false);

    void Assign(bool first)
    {
        if (!Actions.IsEnabled || !SaveDraft()) return;
        if (!Try(() => book.Assign(first))) return;
        Slot(PlayA, "A", book.State.A, false);
        Slot(PlayB, "B", book.State.B, false);
        Status.Text = $"{book.Current!.Title} assigned to {(first ? "A" : "B")}.";
    }

    void ListenA(object sender, RoutedEventArgs e) => Listen(book.State.A);
    void ListenB(object sender, RoutedEventArgs e) => Listen(book.State.B);
    void ListenCurrent(object sender, RoutedEventArgs e) => Listen(book.State.Selected);

    void Listen(int number)
    {
        if (number == 0 || !Actions.IsEnabled || !SaveDraft()) return;
        StopPlayback();
        if (number != book.State.Selected)
        {
            if (!Try(() => book.Select(number, book.State.Cue))) return;
            Refresh();
        }
        var take = book.State.Takes[number - 1];
        Try(() =>
        {
            startBlock = book.State.Cue;
            speaker.Stream = new MemoryStream(take.Wav(startBlock));
            speaker.Play();
            playback.Restart();
            timer.Start();
            Status.Text = $"Playing {take.Title} from {startBlock / 4.0:0.00} s · Esc to stop";
        });
    }

    void Export(object sender, RoutedEventArgs e)
    {
        var dialog = new SaveFileDialog
        {
            Filter = "WAV audio|*.wav", FileName = book.Current!.Title + ".wav", OverwritePrompt = false
        };
        if (dialog.ShowDialog(this) == true && Try(() => book.Export(dialog.FileName)))
            Status.Text = $"Exported {dialog.FileName}";
    }

    void Shortcut(object sender, KeyEventArgs e)
    {
        if (e.Key == Key.Escape)
        {
            if (!playback.IsRunning) return;
            StopPlayback();
            Status.Text = "Playback stopped.";
        }
        else if (Keyboard.Modifiers == ModifierKeys.Control && e.Key == Key.S && Editor.IsEnabled)
            SaveNote(sender, e);
        else if (Note.IsKeyboardFocusWithin || Keyboard.Modifiers != ModifierKeys.None) return;
        else if (e.Key == Key.R && !e.IsRepeat) ToggleRecord(sender, e);
        else if (e.Key == Key.Space && Keyboard.FocusedElement is not Button) Listen(book.State.Selected);
        else if (e.Key == Key.A) Listen(book.State.A);
        else if (e.Key == Key.B) Listen(book.State.B);
        else return;
        e.Handled = true;
    }
}
