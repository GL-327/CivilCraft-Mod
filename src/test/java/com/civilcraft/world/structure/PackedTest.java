package com.civilcraft.world.structure;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.Arrays;
import java.util.Random;
import org.junit.jupiter.api.Test;

class PackedTest {
	@Test
	void whatGoesInComesOut() {
		Random random = new Random(7);
		int[] cells = new int[90_000];
		for (int i = 0; i < cells.length; ) {
			int value = random.nextInt(300) - 1, end = Math.min(cells.length, i + 1 + random.nextInt(400));
			Arrays.fill(cells, i, end, value);
			i = end;
		}
		assertArrayEquals(cells, Packed.unpack(Packed.pack(cells), cells.length));
	}

	@Test
	void oneLongRunIsShort() {
		int[] cells = new int[400_000];
		assertTrue(Packed.pack(cells).length() < 40);
	}

	@Test
	void whatIsNotSaidIsLeftAlone() {
		int[] cells = Packed.unpack(Packed.pack(new int[] {4, 4, 0}), 6);
		assertArrayEquals(new int[] {4, 4, 0, -1, -1, -1}, cells);
		assertEquals(0, Packed.unpack(Packed.pack(new int[0]), 0).length);
		assertArrayEquals(new int[] {-1, -1}, Packed.unpack("", 2));
	}
}
