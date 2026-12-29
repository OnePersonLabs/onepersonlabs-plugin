using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;

namespace Takes;

public record Take(int Number, int Blocks = 1, string Note = "", bool Pending = true, bool Recovered = false)
{
    public const int Rate = 16000;
    public const int Limit = 20;
    public string Title => $"Take {Number:00}";
    public string Duration => $"{Blocks / 4.0:0.00} s";

    public short[] Samples()
    {
        var samples = new short[Blocks * Rate / 4];
        var noise = new Random(Number);
        double gust = 0;
        double pressure = 0;
        for (int i = 0; i < samples.Length; i++)
        {
            if (i % 800 == 0)
                gust = noise.NextDouble();
            pressure = pressure * 0.91 + noise.NextDouble() - 0.5;
            var fade = Math.Min(1, Math.Min(i, samples.Length - i - 1) / 160.0);
            samples[i] = (short)(pressure * fade * (800 + 4700 * gust));
        }
        return samples;
    }

    public byte[] Wav(int startBlock = 0)
    {
        var samples = Samples().AsSpan(startBlock * Rate / 4);
        int bytes = samples.Length * sizeof(short);
        using var output = new MemoryStream();
        using var writer = new BinaryWriter(output);
        writer.Write("RIFF"u8);
        writer.Write(36 + bytes);
        writer.Write("WAVEfmt "u8);
        writer.Write(16);
        writer.Write((short)1);
        writer.Write((short)1);
        writer.Write(Rate);
        writer.Write(Rate * 2);
        writer.Write((short)2);
        writer.Write((short)16);
        writer.Write("data"u8);
        writer.Write(bytes);
        foreach (short sample in samples)
            writer.Write(sample);
        return output.ToArray();
    }
}

public record Pages(List<Take> Takes, int Selected = 0, int A = 0, int B = 0, int Cue = 0);

public sealed class Notebook : IDisposable
{
    readonly FileStream lease;
    readonly string path;
    public Pages State { get; private set; }
    public Take? Current => State.Takes.FirstOrDefault(t => t.Number == State.Selected);
    public Take? Recovered { get; }

    public Notebook(string folder)
    {
        Directory.CreateDirectory(folder);
        path = Path.Combine(folder, "notebook.json");
        lease = File.Open(path + ".lock", FileMode.OpenOrCreate, FileAccess.ReadWrite, FileShare.None);
        try
        {
            State = File.Exists(path)
                ? JsonSerializer.Deserialize<Pages>(File.ReadAllText(path)) ?? throw new InvalidDataException()
                : new Pages([]);
            if (Current is { Pending: true } pending)
            {
                Recovered = pending with { Pending = false, Recovered = true };
                Update(Recovered);
            }
        }
        catch
        {
            lease.Dispose();
            throw;
        }
    }

    public void Dispose() => lease.Dispose();

    void Commit(Pages next)
    {
        using (var file = File.Create(path + ".new"))
        {
            JsonSerializer.Serialize(file, next);
            file.Flush(true);
        }
        File.Move(path + ".new", path, true);
        State = next;
    }

    void Update(Take take)
    {
        var list = new List<Take>(State.Takes);
        list[take.Number - 1] = take;
        Commit(State with { Takes = list });
    }

    public void Start()
    {
        int number = State.Takes.Count + 1;
        Commit(State with { Takes = [.. State.Takes, new Take(number)], Selected = number, Cue = 0 });
    }

    public void Advance(bool stop)
    {
        var take = Current!;
        int blocks = take.Blocks + (stop ? 0 : 1);
        Update(take with { Blocks = blocks, Pending = !stop && blocks < Take.Limit });
    }

    public void Select(int number, int cue = 0)
    {
        int blocks = State.Takes[number - 1].Blocks;
        Commit(State with { Selected = number, Cue = Math.Clamp(cue, 0, blocks - 1) });
    }
    public void Annotate(string note) => Update(Current! with { Note = note });

    public void Assign(bool first)
    {
        int number = State.Selected;
        Commit(first
            ? State with { A = number, B = State.B == number ? 0 : State.B }
            : State with { B = number, A = State.A == number ? 0 : State.A });
    }

    public void Export(string destination)
    {
        using var file = new FileStream(destination, FileMode.CreateNew);
        file.Write(Current!.Wav());
    }
}
