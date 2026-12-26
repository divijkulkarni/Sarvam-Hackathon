// Two seconds of deterministic mono PCM, never read a developer's recording.
const buffer = Buffer.alloc(44 + 32000 * 2);
buffer.write("RIFF");
buffer.writeUInt32LE(buffer.length - 8, 4);
buffer.write("WAVEfmt ", 8);
buffer.writeUInt32LE(16, 16);
buffer.writeUInt16LE(1, 20);
buffer.writeUInt16LE(1, 22);
buffer.writeUInt32LE(16000, 24);
buffer.writeUInt32LE(32000, 28);
buffer.writeUInt16LE(2, 32);
buffer.writeUInt16LE(16, 34);
buffer.write("data", 36);
buffer.writeUInt32LE(buffer.length - 44, 40);
for (let i = 0; i < 32000; i++)
  buffer.writeInt16LE(
    Math.round(3000 * Math.sin((2 * Math.PI * 440 * i) / 16000)),
    44 + 2 * i,
  );
export const sample = { name: "sample.wav", mimeType: "audio/wav", buffer };
