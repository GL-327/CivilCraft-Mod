package com.civilcraft.world.structure;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.io.EOFException;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.util.Arrays;
import java.util.Base64;
import java.util.zip.DeflaterOutputStream;
import java.util.zip.InflaterInputStream;

/** A long row of small numbers as one short line of text: runs of the same number, squeezed and written in base 64. */
final class Packed {
	private Packed() {
	}

	/** Every number is -1 or more. */
	static String pack(int[] cells) {
		ByteArrayOutputStream bytes = new ByteArrayOutputStream();
		try (DataOutputStream out = new DataOutputStream(new DeflaterOutputStream(bytes))) {
			for (int i = 0; i < cells.length; ) {
				int end = i + 1;
				while (end < cells.length && cells[end] == cells[i]) {
					end++;
				}
				write(out, cells[i] + 1);
				write(out, end - i);
				i = end;
			}
		} catch (IOException e) {
			throw new UncheckedIOException(e);
		}
		return Base64.getEncoder().encodeToString(bytes.toByteArray());
	}

	/** The first {@code count} numbers of a line. What the line does not say is -1. */
	static int[] unpack(String line, int count) {
		int[] cells = new int[count];
		Arrays.fill(cells, -1);
		try (DataInputStream in = new DataInputStream(new InflaterInputStream(new ByteArrayInputStream(Base64.getDecoder().decode(line))))) {
			for (int i = 0; i < count; ) {
				int value = read(in) - 1;
				int run = read(in);
				if (run <= 0) {
					break;
				}
				Arrays.fill(cells, i, Math.min(count, i + run), value);
				i += run;
			}
		} catch (EOFException e) {
			// A line that ends early: the rest stays -1.
			return cells;
		} catch (IOException e) {
			throw new UncheckedIOException(e);
		}
		return cells;
	}

	private static void write(DataOutputStream out, int number) throws IOException {
		int left = number;
		while (left >= 0x80) {
			out.writeByte(left & 0x7F | 0x80);
			left >>>= 7;
		}
		out.writeByte(left);
	}

	private static int read(DataInputStream in) throws IOException {
		int number = 0;
		for (int shift = 0; ; shift += 7) {
			int next = in.readUnsignedByte();
			number |= (next & 0x7F) << shift;
			if ((next & 0x80) == 0) {
				return number;
			}
		}
	}
}
