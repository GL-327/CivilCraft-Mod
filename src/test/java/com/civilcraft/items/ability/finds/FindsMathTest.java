package com.civilcraft.items.ability.finds;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import net.minecraft.core.BlockPos;
import org.junit.jupiter.api.Test;

class FindsMathTest {
	@Test
	void theBeamsPassOverEveryHeadingOnceInHalfATurn() {
		for (double heading = -180; heading < 180; heading += 0.7) {
			int passes = 0;
			for (int tick = 0; tick < 180 / Lamp.SWEEP; tick++) {
				if (Lamp.passes(tick * Lamp.SWEEP, heading)) {
					passes++;
				}
			}
			assertEquals(1, passes, "heading " + heading);
		}
	}

	@Test
	void headingsAreCountedTheWayTheBeamsAreTurned() {
		assertEquals(0, Lamp.heading(0, 5), 1.0e-6);
		assertEquals(90, Lamp.heading(5, 0), 1.0e-6);
		assertTrue(Lamp.passes(85, Lamp.heading(5, 0)));
		assertTrue(Lamp.passes(265, Lamp.heading(5, 0)), "the other beam comes over it half a turn later");
	}

	@Test
	void bothPegsBelongToTheBox() {
		Twine.Box box = Twine.Box.of(new BlockPos(3, 70, -4), new BlockPos(-2, 64, 5));
		assertEquals(new Twine.Box(6, 7, 10), box);
		assertEquals(420, box.blocks());
		assertEquals(10, box.longest());
		assertEquals(1, Twine.Box.of(BlockPos.ZERO, BlockPos.ZERO).blocks());
	}
}
